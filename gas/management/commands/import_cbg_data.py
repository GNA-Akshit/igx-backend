import csv
import os
from django.core.management.base import BaseCommand
from gas.models import CBGPlant


class Command(BaseCommand):
    help = 'Import CBG plant data from CSV file'

    def add_arguments(self, parser):
        parser.add_argument('csv_file', type=str, help='Path to the CSV file')

    def handle(self, *args, **options):
        csv_file = options['csv_file']
        
        if not os.path.exists(csv_file):
            self.stdout.write(
                self.style.ERROR(f'CSV file not found: {csv_file}')
            )
            return

        # Clear existing data (optional - comment out if you want to keep existing data)
        CBGPlant.objects.all().delete()
        self.stdout.write('Cleared existing CBG plant data')

        imported_count = 0
        skipped_count = 0

        with open(csv_file, 'r', encoding='utf-8') as file:
            csv_reader = csv.DictReader(file)
            
            for row in csv_reader:
                try:
                    # Create CBGPlant object
                    cbg_plant = CBGPlant.objects.create(
                        plant_name=row['Name of the Plant'].strip(),
                        entity_name=row['Name of the Entity'].strip(),
                        plant_type=row['Type of the Plant'].strip(),
                        status=row['Status of the Plant'].strip(),
                        gas_production_capacity=row['Gas Production Capacity'].strip(),
                        feedstock_capacity=row['Feedstock Capacity'].strip(),
                        bioslurry_production_capacity=row['Bioslurry Production Capacity'].strip(),
                        fom_production_capacity=row['FOM Production Capacity'].strip(),
                        lfom_production_capacity=row['LFOM Production Capacity'].strip(),
                        state=row['State'].strip()
                    )
                    imported_count += 1
                    
                    if imported_count % 100 == 0:
                        self.stdout.write(f'Imported {imported_count} records...')
                        
                except Exception as e:
                    self.stdout.write(
                        self.style.WARNING(f'Error importing row: {row.get("Name of the Plant", "Unknown")} - {str(e)}')
                    )
                    skipped_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Import completed! Imported: {imported_count}, Skipped: {skipped_count}'
            )
        ) 