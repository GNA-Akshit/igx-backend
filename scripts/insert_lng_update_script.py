import csv
from django.db import transaction
from gas.models import LNGUtilization  # Replace 'your_app' with your actual app name

file_path = 'scripts/LNG Terminal utilization_jul25.csv'  # Make sure it's in the root or provide full path
LNGUtilization.objects.filter(month='Jul`25').delete()
with open(file_path, newline='', encoding='utf-8') as csvfile:
    reader = csv.DictReader(csvfile)
    objects = []
    with transaction.atomic():
        for row in reader:
            print(row)
            utilization = row['Utilization']
            utilization = float(utilization) if utilization else None
            obj = LNGUtilization(
                location=row['\ufeffLocation'].strip(),
                promoter=row['Promoter'].strip(),
                capacity_mtpa=float(row['Capacity_MTPA']),
                month=row['Month'].strip(),
                year=int(row['Year']),
                fiscal_year=row['Fiscal Year'].strip(),
                utilization=utilization
            )
            objects.append(obj)
        # LNGUtilization.objects.all().delete()
        LNGUtilization.objects.bulk_create(objects)
        print(f"Inserted {len(objects)} records successfully.")
