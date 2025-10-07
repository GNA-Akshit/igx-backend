import pandas as pd
from gas.models import GasPipeline
import datetime

# Load the normalized pipeline data

df = pd.read_csv('./scripts/transformed_pipeline_data_corrected_final (1).csv')
# GasPipeline.objects.filter().delete()
GasPipeline.objects.filter(file_date='2025-03-31').delete()
for _, row in df.iterrows():
    GasPipeline.objects.create(
        nature=row['nature'],
        length_km=row['length_km'],
        capacity_mmscmd=row['capacity_mmscmd'],
        company=row['company'],
        year=2025,
        file_date=datetime.datetime.strptime(row['file_date'], '%d.%m.%Y')
    )
