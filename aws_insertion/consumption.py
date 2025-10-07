import os
import django
import pandas as pd
from gas.models import Consumption, Sector, SectorType  # Change 'your_app' to your actual Django app name
# Path to the uploaded CSV file
file_path = "./aws_data/igx/sectoral_consumption.csv"  # Update if necessary
df = pd.read_csv(file_path)
column_mapping = {
    "month": "month",
    "year": "year",
    "sector": "sector",
    "sector_type": "sector_type",
    "domestic": "domestic_consumption",
    "rlng": "rlng_consumption"
}
df.rename(columns=column_mapping, inplace=True)
expected_columns = ["month", "year", "sector", "sector_type", "domestic_consumption", "rlng_consumption"]
for col in expected_columns:
    if col not in df.columns:
        df[col] = None
objects = []
for _, row in df.iterrows():
    sector_type_instance, _ = SectorType.objects.get_or_create(sector_type=row["sector_type"])
    sector_instance, _ = Sector.objects.get_or_create(sector_name=row["sector"], sector_type=sector_type_instance)
    obj = Consumption(
        sector=sector_instance,
        month=row["month"],
        year=int(row["year"]),
        domestic_consumption=row["domestic_consumption"],
        rlng_consumption=row["rlng_consumption"]
    )
    objects.append(obj)
Consumption.objects.all().delete()
Consumption.objects.bulk_create(objects)
print("Sectoral Consumption data inserted successfully!")
