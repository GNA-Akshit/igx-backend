@echo off
REM Automated Data Pipeline Runner for IGX Backend
REM This script activates the conda environment and runs the data pipeline

echo Starting IGX Data Pipeline...

REM Activate conda environment
echo Activating conda environment 'insights'...
call conda activate insights

REM Check if conda environment is activated
if errorlevel 1 (
    echo Failed to activate 'insights' environment
    pause
    exit /b 1
)

echo Successfully activated 'insights' environment

REM Navigate to project directory
cd /d "%~dp0"

REM Run the automated pipeline
echo Running automated data pipeline...
python aws_insertion\automated_data_pipeline.py %*

REM Check pipeline result
if errorlevel 1 (
    echo Pipeline failed!
    pause
    exit /b 1
) else (
    echo Pipeline completed successfully!
)

pause





