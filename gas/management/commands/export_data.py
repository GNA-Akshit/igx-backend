from django.core.management.base import BaseCommand
import json
from gas.models import (
    SectorType, Sector, Consumption, State, 
    ProductionType, Production, LNGImport,
    PowerStationSector, PowerStation
)

class Command(BaseCommand):
    help = 'Export data from gas models to JSON files'

    def handle(self, *args, **options):
        # Create a dictionary to store all data
        data = {
            'sector_types': [],
            'sectors': [],
            'consumptions': [],
            'states': [],
            'production_types': [],
            'productions': [],
            'lng_imports': [],
            'power_station_sectors': [],
            'power_stations': []
        }

        # Export SectorType data
        for obj in SectorType.objects.all():
            data['sector_types'].append({
                'id': obj.id,
                'sector_type': obj.sector_type
            })

        # Export Sector data
        for obj in Sector.objects.all():
            data['sectors'].append({
                'id': obj.id,
                'sector_name': obj.sector_name,
                'sector_type_id': obj.sector_type_id
            })

        # Export Consumption data
        for obj in Consumption.objects.all():
            data['consumptions'].append({
                'id': obj.id,
                'sector_id': obj.sector_id,
                'month': obj.month,
                'year': obj.year,
                'domestic_consumption': obj.domestic_consumption,
                'rlng_consumption': obj.rlng_consumption
            })

        # Export State data
        for obj in State.objects.all():
            data['states'].append({
                'id': obj.id,
                'state_name': obj.state_name,
                'state_acr': obj.state_acr
            })

        # Export ProductionType data
        for obj in ProductionType.objects.all():
            data['production_types'].append({
                'id': obj.id,
                'production_type': obj.production_type
            })

        # Export Production data
        for obj in Production.objects.all():
            data['productions'].append({
                'id': obj.id,
                'aws_id': obj.aws_id,
                'state_id': obj.state_id,
                'month': obj.month,
                'year': obj.year,
                'value': obj.value,
                'production_type_id': obj.production_type_id,
                'production_location_type': obj.production_location_type
            })

        # Export LNGImport data
        for obj in LNGImport.objects.all():
            data['lng_imports'].append({
                'id': obj.id,
                'month': obj.month,
                'year': obj.year,
                'mmt': obj.mmt,
                'mmscm': obj.mmscm,
                'million_usd': obj.million_usd,
                'rs_crore': obj.rs_crore
            })

        # Export PowerStationSector data
        for obj in PowerStationSector.objects.all():
            data['power_station_sectors'].append({
                'id': obj.id,
                'name': obj.name
            })

        # Export PowerStation data
        for obj in PowerStation.objects.all():
            data['power_stations'].append({
                'id': obj.id,
                'power_station_name': obj.power_station_name,
                'installed_capacity_mw': obj.installed_capacity_mw,
                'state_id': obj.state_id,
                'tentative_generation_during_the_month_mus': obj.tentative_generation_during_the_month_mus,
                'actual_generation_mus': obj.actual_generation_mus,
                'domestic_gas_alloted_mmscmd_apm_non_apm_pmt': obj.domestic_gas_alloted_mmscmd_apm_non_apm_pmt,
                'domestic_gas_alloted_mmscmd_kgd_six_firm': obj.domestic_gas_alloted_mmscmd_kgd_six_firm,
                'domestic_gas_alloted_mmscmd_total': obj.domestic_gas_alloted_mmscmd_total,
                'rlng_imported_long_term_contratcs': obj.rlng_imported_long_term_contratcs,
                'gas_consumed_supplied_mmscmd_domestic_apm_non_apm_pmt': obj.gas_consumed_supplied_mmscmd_domestic_apm_non_apm_pmt,
                'gas_consumed_supplied_mmscmd_domestic_kgd_six_auctioned': obj.gas_consumed_supplied_mmscmd_domestic_kgd_six_auctioned,
                'gas_consumed_supplied_mmscmd_domestic_total': obj.gas_consumed_supplied_mmscmd_domestic_total,
                'gas_consumed_supplied_mmscmd_rlng_imported_long_term': obj.gas_consumed_supplied_mmscmd_rlng_imported_long_term,
                'gas_consumed_supplied_mmscmd_rlng_imported_spot': obj.gas_consumed_supplied_mmscmd_rlng_imported_spot,
                'gas_consumed_supplied_mmscmd_rlng_imported_total': obj.gas_consumed_supplied_mmscmd_rlng_imported_total,
                'gas_consumed_supplied_mmscmd_total': obj.gas_consumed_supplied_mmscmd_total,
                'alternate_fuel_used_kl_naptha': obj.alternate_fuel_used_kl_naptha,
                'alternate_fuel_used_kl_hsd': obj.alternate_fuel_used_kl_hsd,
                'sector_id': obj.sector_id,
                'plant_connected': obj.plant_connected,
                'month': obj.month,
                'year': obj.year
            })

        # Save to JSON file
        with open('gas_data_export.json', 'w') as f:
            json.dump(data, f, indent=2)

        self.stdout.write(self.style.SUCCESS('Successfully exported data to gas_data_export.json')) 