import pandas as pd
from gas.models import LNGTerminal

# Load the Excel or pre-cleaned CSV if exported
df = pd.read_csv('./scripts/Normalized_LNG_Terminal_Data_with_Periods.csv')  # or use the DataFrame directly
LNGTerminal.objects.all().delete()
for _, row in df.iterrows():
    LNGTerminal.objects.create(
        location=row['location'],
        promoters=row['promoters'],
        capacity_mmtpa=row['capacity_mmtpa'],
        utilization_percent=row['utilization_percent'],
        period=row['period']
    )
