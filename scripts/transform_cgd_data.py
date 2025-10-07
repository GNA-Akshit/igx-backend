print('Script started')
import pandas as pd
import numpy as np
from datetime import datetime
import traceback

def transform_cgd_data():
    try:
        # Read the CSV file
        df = pd.read_csv('scripts/transformed_cgd_data-may-2025.csv')
        
        # Remove the first column which contains the title text
        df = df.drop(df.columns[0], axis=1)
        
        # Clean up the data
        # Replace empty strings with NaN
        df = df.replace('', np.nan)
        
        # Convert numeric columns
        numeric_columns = [
            'PNG Domestic Connections (Nos.) Total MWP Target',
            'PNG Domestic Connections (Nos.)  Pro-Rata Target', 
            'PNG Domestic Connections (Nos.) Achievement',
            'CNG Stations (Nos.) Total MWP Target',
            'CNG Stations (Nos.) Pro-Rata Target',
            'CNG Stations (Nos.) Achievement',
            'Pipeline (inch-Km) Total MWP Target',
            'Pipeline (inch-Km) Pro-Rata Target',
            'Pipeline (inch-Km) Achievement'
        ]
        
        for col in numeric_columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # Set the date to 31.05.2025 as requested
        df['Date'] = '31.05.2025'
        
        # Clean up the authorization date column
        # Remove the extra text in parentheses and keep only the date
        df['Date of Authorization'] = df['Date of Authorization'].astype(str).str.split('(').str[0].str.strip()
        
        # Convert authorization dates to proper format
        def clean_date(date_str):
            if pd.isna(date_str) or date_str == 'nan':
                return None
            try:
                # Handle different date formats
                if '00:00:00' in str(date_str):
                    return pd.to_datetime(date_str).strftime('%d-%m-%Y')
                elif '-' in str(date_str):
                    # Handle dates like "22-06-2016"
                    return str(date_str)
                else:
                    return str(date_str)
            except:
                return str(date_str)
        
        df['Date of Authorization'] = df['Date of Authorization'].apply(clean_date)
        
        # Fill NaN values with appropriate defaults
        df = df.fillna({
            'PNG Domestic Connections (Nos.) Total MWP Target': 0,
            'PNG Domestic Connections (Nos.)  Pro-Rata Target': 0,
            'PNG Domestic Connections (Nos.) Achievement': 0,
            'CNG Stations (Nos.) Total MWP Target': 0,
            'CNG Stations (Nos.) Pro-Rata Target': 0,
            'CNG Stations (Nos.) Achievement': 0,
            'Pipeline (inch-Km) Total MWP Target': 0,
            'Pipeline (inch-Km) Pro-Rata Target': 0,
            'Pipeline (inch-Km) Achievement': 0
        })
        
        # Convert numeric columns back to integers where appropriate
        integer_columns = [
            'PNG Domestic Connections (Nos.) Total MWP Target',
            'PNG Domestic Connections (Nos.)  Pro-Rata Target',
            'PNG Domestic Connections (Nos.) Achievement',
            'CNG Stations (Nos.) Total MWP Target',
            'CNG Stations (Nos.) Pro-Rata Target',
            'CNG Stations (Nos.) Achievement'
        ]
        
        for col in integer_columns:
            df[col] = df[col].astype(int)
        
        # Round pipeline columns to 2 decimal places
        pipeline_columns = ['Pipeline (inch-Km) Total MWP Target', 'Pipeline (inch-Km) Pro-Rata Target', 'Pipeline (inch-Km) Achievement']
        for col in pipeline_columns:
            df[col] = df[col].round(2)
        
        # Save the transformed data
        output_file = 'scripts/transformed_cgd_data.csv'
        df.to_csv(output_file, index=False)
        
        print(f"Transformed data saved to {output_file}")
        print(f"Total records processed: {len(df)}")
        
        # Display first few rows
        print("\nFirst 5 rows of transformed data:")
        print(df.head().to_string())
        
        return df
    except Exception as e:
        print('An error occurred:')
        traceback.print_exc()

if __name__ == "__main__":
    transform_cgd_data() 