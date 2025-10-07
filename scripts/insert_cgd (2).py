import pandas as pd
from datetime import datetime
from gas.models import CGDProgress  # Change to your actual app name
from django.db import transaction
# Load Excel file
df = pd.read_csv("./scripts/cgd_may-2025_reformatted_v3.csv")
# df['Date'] = df['S.No'].str.extract(r'(\d{1,2}\.\d{1,2}\.\d{4})')[0]
# df['Date'] = pd.to_datetime(df['Date'], format="%d.%m.%Y")

# Extract date using regex

# df['Date'] = df['S.No'].str.extract(r'(\d{1,2}\.\d{1,2}\.\d{4})')[0]
# df['Date'] = pd.to_datetime(df['Date'], format="%d.%m.%Y")
import re

def extract_date(date_str):
    """Extract first valid date in DD-MM-YYYY or DD.MM.YYYY format"""
    if pd.isna(date_str):
        return None
    match = re.search(r'(\d{2})[-\.](\d{2})[-\.](\d{4})', str(date_str))
    if match:
        try:
            return datetime.strptime(match.group(), '%d.%m.%Y')
        except ValueError:
            try:
                return datetime.strptime(match.group(), '%d.%m.%Y')
            except ValueError:
                return None
    return None

# Clean column names
df.columns = [col.strip() for col in df.columns]
df = df.rename(columns={
    'GA ID': 'ga_id',
    'Geographical Area/ CGD Networks': 'geographical_area',
    'State/ Union Territory': 'state_union_territory',
    'Authorized CGD Entity': 'authorized_entity',
    'Date of Authorization': 'authorization_date',
    'PNG Domestic Connections (Nos.) Total MWP Target': 'png_total_target',
    'PNG Domestic Connections (Nos.) Pro-Rata Target': 'png_prorata_target',
    'PNG Domestic Connections (Nos.) Achievement': 'png_achievement',
    'CNG Stations (Nos.) Total MWP Target': 'cng_total_target',
    'CNG Stations (Nos.) Pro-Rata Target': 'cng_prorata_target',
    'CNG Stations (Nos.) Achievement': 'cng_achievement',
    'Pipeline (inch-Km) Total MWP Target': 'pipeline_total_target',
    'Pipeline (inch-Km) Pro-Rata Target': 'pipeline_prorata_target',
    'Pipeline (inch-Km) Achievement': 'pipeline_achievement',
})

# Drop the original S.No column
# df = df.drop(columns=["S.No"])

# Optional: Remove commas and convert numeric columns to proper types
numeric_cols = ['png_total_target', 'png_prorata_target', 'png_achievement']
for col in numeric_cols:
    df[col] = df[col].astype(str).str.replace(',', '').str.strip()
    df[col] = pd.to_numeric(df[col], errors='coerce')
unique_dates = df['Date'].unique()
print(unique_dates)
for date in unique_dates:
    CGDProgress.objects.filter(date=pd.to_datetime(date, format="%d.%m.%Y")).delete()
with transaction.atomic():
    for _, row in df.iterrows():
        CGDProgress.objects.create(
            date=pd.to_datetime(row['Date'], format="%d.%m.%Y"),
            ga_id=row['ga_id'],
            geographical_area=row['geographical_area'],
            state_union_territory=row['state_union_territory'],
            authorized_entity=row['authorized_entity'],
            authorization_date=row['authorization_date'],
            png_total_target=row['png_total_target'],
            png_prorata_target=row['png_prorata_target'],
            png_achievement=row['png_achievement'],
            cng_total_target=row['cng_total_target'],
            cng_prorata_target=row['cng_prorata_target'],
            cng_achievement=row['cng_achievement'],
            pipeline_total_target=row['pipeline_total_target'],
            pipeline_prorata_target=row['pipeline_prorata_target'],
            pipeline_achievement=row['pipeline_achievement']
        )

print("✅ Data inserted successfully.")