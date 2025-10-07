#!/bin/bash

# Automated Data Pipeline Runner for IGX Backend
# This script activates the conda environment and runs the data pipeline

echo "Starting IGX Data Pipeline..."

# Activate conda environment
echo "Activating conda environment 'insights'..."
source ~/miniconda3/etc/profile.d/conda.sh
conda activate insights

# Check if conda environment is activated
if [ $? -eq 0 ]; then
    echo "Successfully activated 'insights' environment"
else
    echo "Failed to activate 'insights' environment"
    exit 1
fi

# Navigate to project directory
cd "$(dirname "$0")"

# Run the automated pipeline
echo "Running automated data pipeline..."
python aws_insertion/automated_data_pipeline.py "$@"

# Check pipeline result
if [ $? -eq 0 ]; then
    echo "Pipeline completed successfully!"
else
    echo "Pipeline failed!"
    exit 1
fi





