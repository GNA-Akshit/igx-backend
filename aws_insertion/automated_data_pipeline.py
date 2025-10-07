#!/usr/bin/env python3
"""
Automated Data Pipeline for IGX Backend
========================================

This script automates the entire process of:
1. Extracting data from AWS Cassandra
2. Converting to CSV format
3. Processing and transforming the data
4. Inserting into Django models

Usage:
    python automated_data_pipeline.py [--tables TABLE1,TABLE2] [--batch-size BATCH_SIZE] [--keyspace KEYSPACE]
"""

import os
import sys
import django
import pandas as pd
import argparse
from pathlib import Path
from datetime import datetime
import logging

# Setup Django environment
sys.path.append(str(Path(__file__).parent.parent))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'igx.settings')
django.setup()

# Import Django models and AWS utilities
from gas.models import Consumption, Sector, SectorType, Production, ProductionType, State, LNGImport
from aws.tableToExcel import table_to_csv

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('data_pipeline.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class AutomatedDataPipeline:
    def __init__(self, keyspace='gna_database', batch_size=3000, output_folder='aws_data/igx'):
        self.keyspace = keyspace
        self.batch_size = batch_size
        self.output_folder = output_folder
        self.tables = {
            'sectoral_consumption': {
                'model': Consumption,
                'processor': self._process_consumption_data,
                'column_mapping': {
                    "month": "month",
                    "year": "year",
                    "sector": "sector",
                    "sector_type": "sector_type",
                    "domestic": "domestic_consumption",
                    "rlng": "rlng_consumption"
                }
            },
            'lng_import': {
                'model': LNGImport,
                'processor': self._process_lng_data,
                'column_mapping': None  # Special handling for LNG data
            },
            'natural_gas_gross_net_production': {
                'model': Production,
                'processor': self._process_production_data,
                'column_mapping': {
                    "month": "month",
                    "production_type": "production_type",
                    "state": "state",
                    "type": "production_location_type",
                    "value": "value",
                    "year": "year"
                }
            }
        }
        
        # Create output directory
        os.makedirs(self.output_folder, exist_ok=True)
        
    def extract_data_from_cassandra(self, table_name):
        """Extract data from AWS Cassandra and save as CSV"""
        try:
            logger.info(f"Extracting data from {table_name}...")
            csv_path = f"{self.output_folder}/{table_name}.csv"
            
            # Use the existing tableToExcel function
            table_to_csv(table_name, self.keyspace, self.batch_size, self.output_folder)
            
            if os.path.exists(csv_path):
                logger.info(f"Successfully extracted {table_name} to {csv_path}")
                return csv_path
            else:
                logger.error(f"Failed to create CSV file for {table_name}")
                return None
                
        except Exception as e:
            logger.error(f"Error extracting data from {table_name}: {str(e)}")
            return None
    
    def _process_consumption_data(self, df):
        """Process consumption data and prepare for insertion"""
        try:
            # Rename columns
            column_mapping = self.tables['sectoral_consumption']['column_mapping']
            df.rename(columns=column_mapping, inplace=True)
            
            # Ensure all expected columns are present
            expected_columns = ["month", "year", "sector", "sector_type", "domestic_consumption", "rlng_consumption"]
            for col in expected_columns:
                if col not in df.columns:
                    df[col] = None
            
            # Clean data
            df = df.dropna(subset=['sector', 'sector_type'])
            
            return df
            
        except Exception as e:
            logger.error(f"Error processing consumption data: {str(e)}")
            return None
    
    def _process_lng_data(self, df):
        """Process LNG import data and prepare for insertion"""
        try:
            # Pivot the data to convert different import types into separate columns
            df_pivot = df.pivot_table(
                index=['year', 'month'], 
                columns='import_of_liquified_natural_gas', 
                values='value', 
                aggfunc='first'
            ).reset_index()
            
            # Rename columns to match the model fields
            column_mapping = {
                'Total LNG Imports (Long Term, Spot) in MMT': 'mmt',
                'Total LNG Imports (Long Term, Spot) in MMSCM': 'mmscm',
                'Total LNG Imports (Long Term, Spot) in MMSCM (P)': 'mmscm_p',
                'Total LNG Imports (Long Term, Spot) in Rs Crore': 'rs_crore',
                'Total LNG Imports (Long Term, Spot) in Million USD': 'million_usd'
            }
            df_pivot.rename(columns=column_mapping, inplace=True)
            
            # Merge 'mmscm' and 'mmscm_p' (taking the first non-null value)
            if 'mmscm_p' in df_pivot.columns:
                df_pivot['mmscm'] = df_pivot[['mmscm', 'mmscm_p']].bfill(axis=1)['mmscm']
                df_pivot.drop(columns=['mmscm_p'], inplace=True)
            
            # Ensure all expected columns are present
            expected_columns = ['year', 'month', 'mmt', 'mmscm', 'million_usd', 'rs_crore']
            for col in expected_columns:
                if col not in df_pivot.columns:
                    df_pivot[col] = None
            
            return df_pivot
            
        except Exception as e:
            logger.error(f"Error processing LNG data: {str(e)}")
            return None
    
    def _process_production_data(self, df):
        """Process production data and prepare for insertion"""
        try:
            # Rename columns
            column_mapping = self.tables['natural_gas_gross_net_production']['column_mapping']
            df.rename(columns=column_mapping, inplace=True)
            
            # Ensure all expected columns are present
            expected_columns = ["month", "production_type", "state", "production_location_type", "value", "year"]
            for col in expected_columns:
                if col not in df.columns:
                    df[col] = None
            
            # Clean data
            df = df.dropna(subset=['production_type', 'state'])
            
            return df
            
        except Exception as e:
            logger.error(f"Error processing production data: {str(e)}")
            return None
    
    def insert_consumption_data(self, df):
        """Insert consumption data into Django models"""
        try:
            logger.info("Inserting consumption data...")
            
            # Clear existing data
            Consumption.objects.all().delete()
            logger.info("Cleared existing consumption data")
            
            objects = []
            for _, row in df.iterrows():
                try:
                    # Get or create Foreign Key instances
                    sector_type_instance, _ = SectorType.objects.get_or_create(
                        sector_type=row["sector_type"]
                    )
                    sector_instance, _ = Sector.objects.get_or_create(
                        sector_name=row["sector"], 
                        sector_type=sector_type_instance
                    )
                    
                    obj = Consumption(
                        sector=sector_instance,
                        month=row["month"],
                        year=int(row["year"]) if pd.notna(row["year"]) else None,
                        domestic_consumption=row["domestic_consumption"] if pd.notna(row["domestic_consumption"]) else None,
                        rlng_consumption=row["rlng_consumption"] if pd.notna(row["rlng_consumption"]) else None
                    )
                    objects.append(obj)
                    
                except Exception as e:
                    logger.warning(f"Skipping row due to error: {str(e)}")
                    continue
            
            # Bulk insert
            if objects:
                Consumption.objects.bulk_create(objects)
                logger.info(f"Successfully inserted {len(objects)} consumption records")
            else:
                logger.warning("No consumption records to insert")
                
        except Exception as e:
            logger.error(f"Error inserting consumption data: {str(e)}")
            raise
    
    def insert_lng_data(self, df):
        """Insert LNG import data into Django models"""
        try:
            logger.info("Inserting LNG import data...")
            
            # Clear existing data
            LNGImport.objects.all().delete()
            logger.info("Cleared existing LNG import data")
            
            objects = []
            for _, row in df.iterrows():
                try:
                    obj = LNGImport(
                        year=int(row["year"]) if pd.notna(row["year"]) else None,
                        month=row["month"],
                        mmt=row["mmt"] if pd.notna(row["mmt"]) else None,
                        mmscm=row["mmscm"] if pd.notna(row["mmscm"]) else None,
                        million_usd=row["million_usd"] if pd.notna(row["million_usd"]) else None,
                        rs_crore=row["rs_crore"] if pd.notna(row["rs_crore"]) else None,
                    )
                    objects.append(obj)
                    
                except Exception as e:
                    logger.warning(f"Skipping row due to error: {str(e)}")
                    continue
            
            # Bulk insert
            if objects:
                LNGImport.objects.bulk_create(objects)
                logger.info(f"Successfully inserted {len(objects)} LNG import records")
            else:
                logger.warning("No LNG import records to insert")
                
        except Exception as e:
            logger.error(f"Error inserting LNG import data: {str(e)}")
            raise
    
    def insert_production_data(self, df):
        """Insert production data into Django models"""
        try:
            logger.info("Inserting production data...")
            
            # Clear existing data
            Production.objects.all().delete()
            logger.info("Cleared existing production data")
            
            objects = []
            for _, row in df.iterrows():
                try:
                    # Get or create Foreign Key instances
                    state_instance, _ = State.objects.get_or_create(
                        state_name=row["state"]
                    )
                    production_type_instance, _ = ProductionType.objects.get_or_create(
                        production_type=row["production_type"]
                    )
                    
                    obj = Production(
                        aws_id=None,
                        state=state_instance,
                        month=row["month"],
                        year=int(row["year"]) if pd.notna(row["year"]) else None,
                        value=row["value"] if pd.notna(row["value"]) else None,
                        production_type=production_type_instance,
                        production_location_type=row["production_location_type"]
                    )
                    objects.append(obj)
                    
                except Exception as e:
                    logger.warning(f"Skipping row due to error: {str(e)}")
                    continue
            
            # Bulk insert
            if objects:
                Production.objects.bulk_create(objects)
                logger.info(f"Successfully inserted {len(objects)} production records")
            else:
                logger.warning("No production records to insert")
                
        except Exception as e:
            logger.error(f"Error inserting production data: {str(e)}")
            raise
    
    def process_table(self, table_name):
        """Process a single table end-to-end"""
        try:
            logger.info(f"Processing table: {table_name}")
            
            # Extract data from Cassandra
            csv_path = self.extract_data_from_cassandra(table_name)
            if not csv_path:
                logger.error(f"Failed to extract data for {table_name}")
                return False
            
            # Read CSV data
            df = pd.read_csv(csv_path)
            logger.info(f"Loaded {len(df)} rows from {csv_path}")
            
            # Process data based on table type
            table_config = self.tables.get(table_name)
            if not table_config:
                logger.error(f"Unknown table: {table_name}")
                return False
            
            processed_df = table_config['processor'](df)
            if processed_df is None:
                logger.error(f"Failed to process data for {table_name}")
                return False
            
            # Insert data into Django models
            if table_name == 'sectoral_consumption':
                self.insert_consumption_data(processed_df)
            elif table_name == 'lng_import':
                self.insert_lng_data(processed_df)
            elif table_name == 'natural_gas_gross_net_production':
                self.insert_production_data(processed_df)
            
            logger.info(f"Successfully processed table: {table_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error processing table {table_name}: {str(e)}")
            return False
    
    def run_pipeline(self, tables=None):
        """Run the complete data pipeline"""
        start_time = datetime.now()
        logger.info(f"Starting automated data pipeline at {start_time}")
        
        # Determine which tables to process
        if tables is None:
            tables = list(self.tables.keys())
        else:
            # Validate table names
            invalid_tables = [t for t in tables if t not in self.tables]
            if invalid_tables:
                logger.error(f"Invalid table names: {invalid_tables}")
                return False
        
        success_count = 0
        total_count = len(tables)
        
        for table_name in tables:
            logger.info(f"Processing table {tables.index(table_name) + 1}/{total_count}: {table_name}")
            
            if self.process_table(table_name):
                success_count += 1
            else:
                logger.error(f"Failed to process table: {table_name}")
        
        end_time = datetime.now()
        duration = end_time - start_time
        
        logger.info(f"Pipeline completed in {duration}")
        logger.info(f"Successfully processed {success_count}/{total_count} tables")
        
        return success_count == total_count

def main():
    """Main function to run the pipeline"""
    parser = argparse.ArgumentParser(description='Automated Data Pipeline for IGX Backend')
    parser.add_argument('--tables', type=str, help='Comma-separated list of tables to process')
    parser.add_argument('--batch-size', type=int, default=3000, help='Batch size for data extraction')
    parser.add_argument('--keyspace', type=str, default='gna_database', help='Cassandra keyspace name')
    parser.add_argument('--output-folder', type=str, default='aws_data/igx', help='Output folder for CSV files')
    
    args = parser.parse_args()
    
    # Parse tables argument
    tables = None
    if args.tables:
        tables = [t.strip() for t in args.tables.split(',')]
    
    # Create and run pipeline
    pipeline = AutomatedDataPipeline(
        keyspace=args.keyspace,
        batch_size=args.batch_size,
        output_folder=args.output_folder
    )
    
    success = pipeline.run_pipeline(tables)
    
    if success:
        logger.info("Data pipeline completed successfully!")
        sys.exit(0)
    else:
        logger.error("Data pipeline failed!")
        sys.exit(1)

if __name__ == '__main__':
    main()
