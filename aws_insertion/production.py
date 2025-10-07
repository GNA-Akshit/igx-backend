
import pandas as pd
from gas.models import Production, ProductionType, State

# Path to the uploaded CSV file
file_path = "./aws_data/igx/natural_gas_gross_net_production.csv"  # Update if necessary

# Load the raw CSV file
df = pd.read_csv(file_path)
Production.objects.all().delete()
# Rename columns to match the model fields
column_mapping = {
    "month": "month",
    "production_type": "production_type",
    "state": "state",
    "type": "production_location_type",  # Rename "type" to match model
    "value": "value",
    "year": "year"
}
df.rename(columns=column_mapping, inplace=True)

# Ensure all expected columns are present
expected_columns = ["month", "production_type", "state", "production_location_type", "value", "year"]
for col in expected_columns:
    if col not in df.columns:
        df[col] = None  # Fill missing columns with None

# Insert data into Django model
objects = []
for _, row in df.iterrows():
    # Get or create Foreign Key instances
    state_instance, _ = State.objects.get_or_create(state_name=row["state"])  # Replace with actual field in `State`
    production_type_instance, _ = ProductionType.objects.get_or_create(production_type=row["production_type"])

    obj = Production(
        aws_id=None,  # Leaving it blank since no AWS ID is in the dataset
        state=state_instance,
        month=row["month"],
        year=int(row["year"]),
        value=row["value"],
        production_type=production_type_instance,
        production_location_type=row["production_location_type"]
    )
    objects.append(obj)
Production.objects.all().delete()
# Bulk insert into the database
Production.objects.bulk_create(objects)

print("Production data inserted successfully!")
