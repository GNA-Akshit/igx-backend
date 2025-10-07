from django.core.management.base import BaseCommand
import csv
from gas.models import PowerStation

class Command(BaseCommand):
    help = 'Export PowerStation data to CSV with sector name'

    def add_arguments(self, parser):
        parser.add_argument(
            '--output',
            type=str,
            default='powerstation_data.csv',
            help='Output CSV file name (default: powerstation_data.csv)'
        )

    def handle(self, *args, **options):
        output_file = options['output']
        
        # Get all PowerStation objects with related data
        power_stations = PowerStation.objects.select_related('state', 'sector').all()
        
        # Define CSV headers
        fieldnames = [
            'id',
            'power_station_name',
            'installed_capacity_mw',
            'state_name',
            'tentative_generation_during_the_month_mus',
            'actual_generation_mus',
            'domestic_gas_alloted_mmscmd_apm_non_apm_pmt',
            'domestic_gas_alloted_mmscmd_kgd_six_firm',
            'domestic_gas_alloted_mmscmd_total',
            'rlng_imported_long_term_contratcs',
            'gas_consumed_supplied_mmscmd_domestic_apm_non_apm_pmt',
            'gas_consumed_supplied_mmscmd_domestic_kgd_six_auctioned',
            'gas_consumed_supplied_mmscmd_domestic_total',
            'gas_consumed_supplied_mmscmd_rlng_imported_long_term',
            'gas_consumed_supplied_mmscmd_rlng_imported_spot',
            'gas_consumed_supplied_mmscmd_rlng_imported_total',
            'gas_consumed_supplied_mmscmd_total',
            'alternate_fuel_used_kl_naptha',
            'alternate_fuel_used_kl_hsd',
            'sector_name',
            'plant_connected',
            'month',
            'year'
        ]
        
        # Write to CSV
        with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for station in power_stations:
                writer.writerow({
                    'id': station.id,
                    'power_station_name': station.power_station_name,
                    'installed_capacity_mw': station.installed_capacity_mw,
                    'state_name': station.state.state_name,
                    'tentative_generation_during_the_month_mus': station.tentative_generation_during_the_month_mus,
                    'actual_generation_mus': station.actual_generation_mus,
                    'domestic_gas_alloted_mmscmd_apm_non_apm_pmt': station.domestic_gas_alloted_mmscmd_apm_non_apm_pmt,
                    'domestic_gas_alloted_mmscmd_kgd_six_firm': station.domestic_gas_alloted_mmscmd_kgd_six_firm,
                    'domestic_gas_alloted_mmscmd_total': station.domestic_gas_alloted_mmscmd_total,
                    'rlng_imported_long_term_contratcs': station.rlng_imported_long_term_contratcs,
                    'gas_consumed_supplied_mmscmd_domestic_apm_non_apm_pmt': station.gas_consumed_supplied_mmscmd_domestic_apm_non_apm_pmt,
                    'gas_consumed_supplied_mmscmd_domestic_kgd_six_auctioned': station.gas_consumed_supplied_mmscmd_domestic_kgd_six_auctioned,
                    'gas_consumed_supplied_mmscmd_domestic_total': station.gas_consumed_supplied_mmscmd_domestic_total,
                    'gas_consumed_supplied_mmscmd_rlng_imported_long_term': station.gas_consumed_supplied_mmscmd_rlng_imported_long_term,
                    'gas_consumed_supplied_mmscmd_rlng_imported_spot': station.gas_consumed_supplied_mmscmd_rlng_imported_spot,
                    'gas_consumed_supplied_mmscmd_rlng_imported_total': station.gas_consumed_supplied_mmscmd_rlng_imported_total,
                    'gas_consumed_supplied_mmscmd_total': station.gas_consumed_supplied_mmscmd_total,
                    'alternate_fuel_used_kl_naptha': station.alternate_fuel_used_kl_naptha,
                    'alternate_fuel_used_kl_hsd': station.alternate_fuel_used_kl_hsd,
                    'sector_name': station.sector.name,
                    'plant_connected': station.plant_connected,
                    'month': station.month,
                    'year': station.year
                })
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully exported {power_stations.count()} PowerStation records to {output_file}')
        ) 