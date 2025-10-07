import pandas as pd
from gas.models import GasPipeline

# Load the normalized pipeline data
df = pd.read_csv('./scripts/Natural_Gas_Pipeline_Data_31_12_2024.csv')
GasPipeline.objects.filter(year=2024).delete()
for _, row in df.iterrows():
    GasPipeline.objects.create(
        nature=row['nature'],
        length_km=row['length_km'],
        capacity_mmscmd=row['capacity_mmscmd'],
        company=row['company'],
        year=row['year'],
        file_date='2024-12-31'
    )
