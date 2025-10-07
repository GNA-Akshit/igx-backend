# Paste this entire block into the Django shell

# --- IMPORTANT: Replace 'YourModel' with your actual model name ---
# from your_app_name.models import YourModel 
from gas.models import CGDProgress # Assuming the model might be CGDProgress as before

print("Starting State/UT name standardization script...")

# This mapping dictionary contains the original names and the clean, canonical names.
STATE_CLEANUP_MAP = {
    # Typo corrections
    'Uttrakhand': 'Uttarakhand',
    'Madhya Pradesh and Rajashthan': 'Madhya Pradesh and Rajasthan',
    
    # Formatting and connector issues
    'Bihar & Jharkhand': 'Bihar and Jharkhand',
    'Andhra Pradesh,\nTamil Nadu and Karnataka': 'Andhra Pradesh, Karnataka and Tamil Nadu',
    'Andhra Pradesh, Tamil Nadu and\nKarnataka': 'Andhra Pradesh, Karnataka and Tamil Nadu',
    'Andhra Pradesh, Tamil Nadu and Karnataka': 'Andhra Pradesh, Karnataka and Tamil Nadu', # Also standardize order
    
    # Removing (UT) annotation and standardizing
    'Puducherry (UT)': 'Puducherry',
    'Daman and Diu (UT) & Gujarat': 'Daman and Diu and Gujarat', # Standardize and remove (UT)
    'Kerala & Puducherry (UT)': 'Kerala and Puducherry',
    'Puducherry (UT) & Tamil Nadu': 'Puducherry and Tamil Nadu',
}

# This list will hold the records that need to be updated.
records_to_update = []
total_records_scanned = 0

# --- IMPORTANT: Replace 'YourModel' with your actual model name ---
# for record in YourModel.objects.all():
for record in CGDProgress.objects.all(): # Using CGDProgress as an example
    total_records_scanned += 1
    original_name = record.state_union_territory

    # Check if the current name is one of the ones that needs fixing.
    if original_name in STATE_CLEANUP_MAP:
        # Get the corrected name from our map.
        corrected_name = STATE_CLEANUP_MAP[original_name]
        
        # Update the object in memory and add it to our list for bulk update.
        record.state_union_territory = corrected_name
        records_to_update.append(record)
        print(f"QUEUED: '{original_name}'  -->  '{corrected_name}'")

# Update all modified records in a single, efficient database query.
if records_to_update:
    # --- IMPORTANT: Replace 'YourModel' with your actual model name ---
    # YourModel.objects.bulk_update(records_to_update, ['state_union_territory'])
    CGDProgress.objects.bulk_update(records_to_update, ['state_union_territory']) # Using CGDProgress as an example
    print(f"\nScan complete. Scanned {total_records_scanned} records.")
    print(f"Successfully fixed {len(records_to_update)} records in the database.")
else:
    print(f"\nScan complete. Scanned {total_records_scanned} records.")
    print("No records needed fixing based on the provided map.")