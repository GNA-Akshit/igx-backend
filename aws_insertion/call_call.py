import os
import importlib.util
from pathlib import Path

def run_all_scripts():
    # Get the current directory
    current_dir = Path('aws_insertion')
    
    # List of scripts to run (excluding call_call.py and __pycache__)
    scripts = [
        'power_station.py',
        'lng.py',
        'consumption.py',
        'production.py'
    ]
    
    for script_name in scripts:
        script_path = current_dir / script_name
        if script_path.exists():
            print(f"\nExecuting {script_name}...")
            try:
                # Load and execute the script
                spec = importlib.util.spec_from_file_location(script_name[:-3], script_path)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                print(f"Successfully executed {script_name}")
            except Exception as e:
                print(f"Error executing {script_name}: {str(e)}")
        else:
            print(f"Script {script_name} not found")

# Execute the function
run_all_scripts()
