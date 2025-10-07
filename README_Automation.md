# IGX Backend - Automated Data Pipeline

This document explains how to use the new automated data pipeline that replaces the manual process of copying and pasting scripts in the shell.

## Overview

The automated pipeline handles the complete process of:
1. **Extracting data** from AWS Cassandra
2. **Converting to CSV** format
3. **Processing and transforming** the data
4. **Inserting into Django models**

## What's Automated

The pipeline automatically processes these three main data types:
- **Consumption Data** (`sectoral_consumption`)
- **LNG Import Data** (`lng_import`) 
- **Production Data** (`natural_gas_gross_net_production`)

## Files Created

- `aws_insertion/automated_data_pipeline.py` - Main automation script
- `run_pipeline.sh` - Linux/Mac shell script
- `run_pipeline.bat` - Windows batch file
- `requirements.txt` - Python dependencies
- `README_Automation.md` - This documentation

## Prerequisites

1. **Conda Environment**: Ensure the `insights` conda environment is set up
2. **Dependencies**: Install required Python packages
3. **AWS Connection**: Ensure AWS Cassandra connection is configured
4. **Django Setup**: Django project should be properly configured

## Installation

1. **Install Dependencies**:
   ```bash
   conda activate insights
   pip install -r requirements.txt
   ```

2. **Make Scripts Executable** (Linux/Mac):
   ```bash
   chmod +x run_pipeline.sh
   ```

## Usage

### Option 1: Run All Tables (Recommended)

**Linux/Mac:**
```bash
./run_pipeline.sh
```

**Windows:**
```cmd
run_pipeline.bat
```

### Option 2: Run Specific Tables

**Linux/Mac:**
```bash
./run_pipeline.sh --tables "sectoral_consumption,lng_import"
```

**Windows:**
```cmd
run_pipeline.bat --tables "sectoral_consumption,lng_import"
```

### Option 3: Run Directly with Python

```bash
conda activate insights
python aws_insertion/automated_data_pipeline.py --tables "sectoral_consumption,lng_import,natural_gas_gross_net_production"
```

## Command Line Options

The pipeline supports these command-line arguments:

- `--tables`: Comma-separated list of tables to process
- `--batch-size`: Batch size for data extraction (default: 3000)
- `--keyspace`: Cassandra keyspace name (default: 'gna_database')
- `--output-folder`: Output folder for CSV files (default: 'aws_data/igx')

## What Happens During Execution

1. **Environment Setup**: Activates conda environment and Django
2. **Data Extraction**: Connects to AWS Cassandra and extracts data
3. **CSV Conversion**: Saves data to CSV files in the specified folder
4. **Data Processing**: Transforms data according to each table's requirements
5. **Database Insertion**: Clears existing data and inserts new records
6. **Logging**: Provides detailed logs of the entire process

## Logging

The pipeline creates detailed logs:
- **Console Output**: Real-time progress updates
- **Log File**: `data_pipeline.log` with complete execution history
- **Error Handling**: Graceful handling of errors with detailed error messages

## Error Handling

The pipeline includes robust error handling:
- **Individual Row Errors**: Skips problematic rows and continues processing
- **Table-Level Errors**: Logs failures and continues with other tables
- **Connection Errors**: Provides clear error messages for connectivity issues
- **Data Validation**: Ensures data integrity before insertion

## Monitoring Progress

During execution, you'll see:
- Progress indicators for each table
- Row counts and processing statistics
- Success/failure messages for each step
- Total execution time

## Troubleshooting

### Common Issues

1. **Conda Environment Not Found**:
   - Ensure conda is installed and in PATH
   - Check if `insights` environment exists

2. **Django Import Errors**:
   - Verify Django project structure
   - Check if `igx/settings.py` exists

3. **AWS Connection Issues**:
   - Verify AWS credentials and connection settings
   - Check network connectivity

4. **Permission Errors**:
   - Ensure write permissions for output folder
   - Check file permissions for scripts

### Debug Mode

For detailed debugging, you can modify the logging level in the script:
```python
logging.basicConfig(level=logging.DEBUG)
```

## Performance Considerations

- **Batch Size**: Adjust `--batch-size` based on your data volume
- **Memory Usage**: Large datasets may require more memory
- **Network**: AWS connection speed affects extraction time
- **Database**: Bulk insert operations are optimized for performance

## Scheduling

You can schedule the pipeline to run automatically:

### Linux/Mac (Cron)
```bash
# Run daily at 2 AM
0 2 * * * /path/to/your/project/run_pipeline.sh
```

### Windows (Task Scheduler)
- Create a scheduled task pointing to `run_pipeline.bat`
- Set appropriate triggers (daily, weekly, etc.)

## Backup Considerations

The pipeline clears existing data before insertion. Consider:
- **Database Backups**: Regular backups before running the pipeline
- **Data Validation**: Verify data integrity after pipeline execution
- **Rollback Plan**: Keep previous data versions if needed

## Support

For issues or questions:
1. Check the log files for detailed error messages
2. Verify all prerequisites are met
3. Test with a single table first
4. Check Django and AWS connection settings

## Migration from Manual Process

**Before (Manual)**:
```bash
# Extract data
python aws/igx.py

# Process consumption
python aws_insertion/consumption.py

# Process LNG import  
python aws_insertion/lng.py

# Process production
python aws_insertion/production.py
```

**After (Automated)**:
```bash
# Single command for everything
./run_pipeline.sh
```

The automated pipeline reduces manual work from 4+ commands to 1, with better error handling, logging, and reliability.





