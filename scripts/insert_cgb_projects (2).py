import datetime
import pandas as pd
from gas.models import CBGPlantRecord

df = pd.read_csv('./scripts/cbgdata_aug_2025_transformed.csv')
# CBGPlantRecord.objects.all().delete()
CBGPlantRecord.objects.filter(file_date='2025-09-01').delete()
for _, row in df.iterrows():
    CBGPlantRecord.objects.create(
        type=row['type'],
        metric=row['metric'],
        value=row['value'],
        unit=row['unit'],
        agency=row['agency'],
        year=row['year'],

        # 01.05.2024
        file_date=datetime.datetime.strptime(row['file_date'], '%d.%m.%Y'),
        foot_note = row['foot_note']
    )
