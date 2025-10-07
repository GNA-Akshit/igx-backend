import os
import csv
from django.apps import apps

# Define the folder where CSV files are stored
data_folder = "igx_data"

# Map CSV filenames to their corresponding models
model_file_map = {
    "SectorType.csv": "SectorType",
    "Sector.csv": "Sector",
    "Consumption.csv": "Consumption",
    "State.csv": "State",
    "ProductionType.csv": "ProductionType",
    "Production.csv": "Production",
    "LNGImport.csv": "LNGImport",
    "PowerStationSector.csv": "PowerStationSector",
    "PowerStation.csv": "PowerStation",
}

# Helper mappings (add specific mappings if necessary)
sector_type_mapping = {
    "Energy Sector": "Energy Sector",
    "Non Energy Sector": "Non Energy Sector",
}
power_station_sector_mapping = {
    "PowerStationSector object (1)": "Central Sector",
    "PowerStationSector object (2)": "State Sector",
    "PowerStationSector object (3)": "Private Sector",
}

# Helper to resolve ForeignKey relationships
def resolve_foreign_key(row, field, model):
    """Resolve ForeignKey by matching the related field's name."""
    related_model = field.related_model
    related_field_name = None
    related_value = None

    # Customize ForeignKey resolution logic for specific fields
    if field.name == "sector_type":  # SectorType ForeignKey
        related_field_name = "sector_type"
        related_value = sector_type_mapping.get(row.get(field.name), row.get(field.name))
    elif field.name == "sector" and model.__name__ == "PowerStation":  # PowerStationSector ForeignKey
        related_field_name = "name"
        related_value = power_station_sector_mapping.get(row.get(field.name), row.get(field.name))
    elif field.name == "state":  # State ForeignKey
        related_field_name = "state_name"
        related_value = row.get(field.name)
    elif field.name == "production_type":  # ProductionType ForeignKey
        related_field_name = "production_type"
        related_value = row.get(field.name)
    elif field.name == "sector":  # Sector ForeignKey
        related_field_name = "sector_name"
        related_value = row.get(field.name)
    else:
        related_field_name = field.remote_field.field_name
        related_value = row.get(field.name)

    if related_value:
        # Find the related object
        related_instance = related_model.objects.filter(**{related_field_name: related_value}).first()
        if not related_instance:
            raise ValueError(f"Related instance not found for {related_field_name}: {related_value}")
        return related_instance
    return None# Main script to import CSV data into Django models
for filename, model_name in model_file_map.items():
    file_path = os.path.join(data_folder, filename)
    model = apps.get_model("gas", model_name)  # Replace "gas" with your app name

    print(f"Importing data into {model_name} from {filename}...")

    # Open the CSV file
    with open(file_path, mode="r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        objects = []

        # Create model instances for each row
        for row in reader:
            # Convert empty strings to None
            row = {key: (value if value != "" else None) for key, value in row.items()}

            # Resolve ForeignKey fields
            for field in model._meta.fields:
                if field.is_relation:  # If it's a ForeignKey field
                    try:
                        row[field.name] = resolve_foreign_key(row, field, model)
                    except ValueError as e:
                        print(f"Error resolving ForeignKey for row {row}: {e}")
                        row[field.name] = None  # Set to None if resolution fails

            # Create an instance
            try:
                objects.append(model(**row))
            except Exception as e:
                print(f"Error creating instance for row {row}: {e}")

        # Bulk insert into the database
        if objects:
            try:
                model.objects.bulk_create(objects, batch_size=100)
                print(f"Imported {len(objects)} records into {model_name}.")
            except Exception as e:
                print(f"Error during bulk insert for {model_name}: {e}")

print("Data import completed successfully.")