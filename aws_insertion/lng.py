import pandas as pd
from gas.models import LNGImport

# Path to the raw CSV file
file_path = "./aws_data/igx/lng_import.csv"  # Update the path if necessary

# Load the raw CSV file
df = pd.read_csv(file_path)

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
    'Total LNG Imports (Long Term, Spot) in MMSCM (P)': 'mmscm_p',  # Temporary column
    'Total LNG Imports (Long Term, Spot) in Rs Crore': 'rs_crore',
    'Total LNG Imports (Long Term, Spot) in Million USD': 'million_usd'
}
df_pivot.rename(columns=column_mapping, inplace=True)

# Merge 'mmscm' and 'mmscm_p' (taking the first non-null value)
if 'mmscm_p' in df_pivot.columns:
    df_pivot['mmscm'] = df_pivot[['mmscm', 'mmscm_p']].bfill(axis=1)['mmscm']
    df_pivot.drop(columns=['mmscm_p'], inplace=True)  # Drop the temporary column

# Ensure all expected columns are present, filling missing ones with None
expected_columns = ['year', 'month', 'mmt', 'mmscm', 'million_usd', 'rs_crore']
for col in expected_columns:
    if col not in df_pivot.columns:
        df_pivot[col] = None  # Fill missing columns with None

# Insert data into Django model
objects = []
for _, row in df_pivot.iterrows():
    obj = LNGImport(
        year=int(row["year"]),
        month=row["month"],
        mmt=row["mmt"] if not pd.isna(row["mmt"]) else None,
        mmscm=row["mmscm"] if not pd.isna(row["mmscm"]) else None,
        million_usd=row["million_usd"] if not pd.isna(row["million_usd"]) else None,
        rs_crore=row["rs_crore"] if not pd.isna(row["rs_crore"]) else None,
    )
    objects.append(obj)
LNGImport.objects.all().delete()
# Bulk insert into the database
LNGImport.objects.bulk_create(objects)

print("LNG Import data inserted successfully!")
