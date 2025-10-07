from django.core.management.base import BaseCommand
import json
from gas.models import (
    SectorType, Sector, Consumption, State, 
    ProductionType, Production, LNGImport,
    PowerStationSector, PowerStation
)

class Command(BaseCommand):
    help = 'Import data from JSON file to gas models'

    def handle(self, *args, **options):
        try:
            with open('gas_data_export.json', 'r') as f:
                data = json.load(f)

            # Import in correct order to maintain foreign key relationships
            # 1. Import SectorType
            for item in data['sector_types']:
                SectorType.objects.get_or_create(
                    id=item['id'],
                    defaults={'sector_type': item['sector_type']}
                )

            # 2. Import State
            for item in data['states']:
                State.objects.get_or_create(
                    id=item['id'],
                    defaults={
                        'state_name': item['state_name'],
                        'state_acr': item['state_acr']
                    }
                )

            # 3. Import ProductionType
            for item in data['production_types']:
                ProductionType.objects.get_or_create(
                    id=item['id'],
                    defaults={'production_type': item['production_type']}
                )

            # 4. Import PowerStationSector
            for item in data['power_station_sectors']:
                PowerStationSector.objects.get_or_create(
                    id=item['id'],
                    defaults={'name': item['name']}
                )

            # 5. Import Sector
            for item in data['sectors']:
                Sector.objects.get_or_create(
                    id=item['id'],
                    defaults={
                        'sector_name': item['sector_name'],
                        'sector_type_id': item['sector_type_id']
                    }
                )

            # 6. Import Consumption
            for item in data['consumptions']:
                Consumption.objects.get_or_create(
                    id=item['id'],
                    defaults={
                        'sector_id': item['sector_id'],
                        'month': item['month'],
                        'year': item['year'],
                        'domestic_consumption': item['domestic_consumption'],
                        'rlng_consumption': item['rlng_consumption']
                    }
                )

            # 7. Import Production
            for item in data['productions']:
                Production.objects.get_or_create(
                    id=item['id'],
                    defaults={
                        'aws_id': item['aws_id'],
                        'state_id': item['state_id'],
                        'month': item['month'],
                        'year': item['year'],
                        'value': item['value'],
                        'production_type_id': item['production_type_id'],
                        'production_location_type': item['production_location_type']
                    }
                )

            # 8. Import LNGImport
            for item in data['lng_imports']:
                LNGImport.objects.get_or_create(
                    id=item['id'],
                    defaults={
                        'month': item['month'],
                        'year': item['year'],
                        'mmt': item['mmt'],
                        'mmscm': item['mmscm'],
                        'million_usd': item['million_usd'],
                        'rs_crore': item['rs_crore']
                    }
                )

            # 9. Import PowerStation
            for item in data['power_stations']:
                PowerStation.objects.get_or_create(
                    id=item['id'],
                    defaults={
                        'power_station_name': item['power_station_name'],
                        'installed_capacity_mw': item['installed_capacity_mw'],
                        'state_id': item['state_id'],
                        'tentative_generation_during_the_month_mus': item['tentative_generation_during_the_month_mus'],
                        'actual_generation_mus': item['actual_generation_mus'],
                        'domestic_gas_alloted_mmscmd_apm_non_apm_pmt': item['domestic_gas_alloted_mmscmd_apm_non_apm_pmt'],
                        'domestic_gas_alloted_mmscmd_kgd_six_firm': item['domestic_gas_alloted_mmscmd_kgd_six_firm'],
                        'domestic_gas_alloted_mmscmd_total': item['domestic_gas_alloted_mmscmd_total'],
                        'rlng_imported_long_term_contratcs': item['rlng_imported_long_term_contratcs'],
                        'gas_consumed_supplied_mmscmd_domestic_apm_non_apm_pmt': item['gas_consumed_supplied_mmscmd_domestic_apm_non_apm_pmt'],
                        'gas_consumed_supplied_mmscmd_domestic_kgd_six_auctioned': item['gas_consumed_supplied_mmscmd_domestic_kgd_six_auctioned'],
                        'gas_consumed_supplied_mmscmd_domestic_total': item['gas_consumed_supplied_mmscmd_domestic_total'],
                        'gas_consumed_supplied_mmscmd_rlng_imported_long_term': item['gas_consumed_supplied_mmscmd_rlng_imported_long_term'],
                        'gas_consumed_supplied_mmscmd_rlng_imported_spot': item['gas_consumed_supplied_mmscmd_rlng_imported_spot'],
                        'gas_consumed_supplied_mmscmd_rlng_imported_total': item['gas_consumed_supplied_mmscmd_rlng_imported_total'],
                        'gas_consumed_supplied_mmscmd_total': item['gas_consumed_supplied_mmscmd_total'],
                        'alternate_fuel_used_kl_naptha': item['alternate_fuel_used_kl_naptha'],
                        'alternate_fuel_used_kl_hsd': item['alternate_fuel_used_kl_hsd'],
                        'sector_id': item['sector_id'],
                        'plant_connected': item['plant_connected'],
                        'month': item['month'],
                        'year': item['year']
                    }
                )

            self.stdout.write(self.style.SUCCESS('Successfully imported all data'))

        except FileNotFoundError:
            self.stdout.write(self.style.ERROR('gas_data_export.json file not found'))
        except json.JSONDecodeError:
            self.stdout.write(self.style.ERROR('Invalid JSON file'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error importing data: {str(e)}')) 