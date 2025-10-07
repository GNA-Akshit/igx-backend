import os
import django
import pandas as pd

from gas.models import PowerStation, State, PowerStationSector  # Change 'your_app' to your actual Django app name

# Path to the uploaded CSV file
file_path = "./aws_data/igx/Fuel_Report_March_2025.csv"  # Update if necessary

# Load the raw CSV file
df = pd.read_csv(file_path)

# Rename columns to match the model fields
column_mapping = {
    "tentative_generation_during_the_month_mus": "tentative_generation_during_the_month_mus",
    "installed_capacity_mw": "installed_capacity_mw",
    "power_station_name": "power_station_name",
    "generation_mu_actual": "actual_generation_mus",
    
    # Domestic Gas Allotted
    "domestic_gas_alloted_mmscmd_apm_non_apm_pmt": "domestic_gas_alloted_mmscmd_apm_non_apm_pmt",
    "domestic_gas_alloted_mmscmd_kgd_six_firm": "domestic_gas_alloted_mmscmd_kgd_six_firm",
    "domestic_gas_alloted_mmscmd_total": "domestic_gas_alloted_mmscmd_total",

    # RLNG Imported Long-Term Contracts
    "rlng_imported_long_term_contratcs": "rlng_imported_long_term_contratcs",

    # Gas Consumed/Supplied
    "gas_consumed_supplied_mmscmd_domestic_apm_non_apm_pmt": "gas_consumed_supplied_mmscmd_domestic_apm_non_apm_pmt",
    "gas_consumed_supplied_mmscmd_domestic_kgd_six_auctioned_domestic_gas": "gas_consumed_supplied_mmscmd_domestic_kgd_six_auctioned",
    "gas_consumed_supplied_mmscmd_domestic_toatal": "gas_consumed_supplied_mmscmd_domestic_total",
    
    "gas_consumed_supplied_mmscmd_rlng_imported_long_term": "gas_consumed_supplied_mmscmd_rlng_imported_long_term",
    "gas_consumed_supplied_mmscmd_rlng_imported_spot": "gas_consumed_supplied_mmscmd_rlng_imported_spot",
    "gas_consumed_supplied_mmscmd_rlng_imported_total": "gas_consumed_supplied_mmscmd_rlng_imported_total",
    "gas_consumed_supplied_mmscmd_total": "gas_consumed_supplied_mmscmd_total",

    # Alternate Fuel Used
    "alternate_fuel_used_kl_naptha": "alternate_fuel_used_kl_naptha",
    "alternate_fuel_used_kl_hsd": "alternate_fuel_used_kl_hsd",

    # Plant Connection & Sector
    "plant_connected": "plant_connected",
    "sector_type": "sector",

    # Time Details
    "month": "month",
    "year": "year",

    # Foreign Keys
    "state": "state"
}

df.rename(columns=column_mapping, inplace=True)

# Ensure all expected columns are present, filling missing ones with None
expected_columns = [
    "power_station_name", "installed_capacity_mw", "state",
    "tentative_generation_during_the_month_mus", "actual_generation_mus",
    "domestic_gas_alloted_mmscmd_apm_non_apm_pmt", "domestic_gas_alloted_mmscmd_kgd_six_firm",
    "domestic_gas_alloted_mmscmd_total",
    "rlng_imported_long_term_contratcs",
    "gas_consumed_supplied_mmscmd_domestic_apm_non_apm_pmt",
    "gas_consumed_supplied_mmscmd_domestic_kgd_six_auctioned",
    "gas_consumed_supplied_mmscmd_domestic_total",
    "gas_consumed_supplied_mmscmd_rlng_imported_long_term",
    "gas_consumed_supplied_mmscmd_rlng_imported_spot",
    "gas_consumed_supplied_mmscmd_rlng_imported_total",
    "gas_consumed_supplied_mmscmd_total",
    "alternate_fuel_used_kl_naptha", "alternate_fuel_used_kl_hsd",
    "sector", "plant_connected", "month", "year"
]

for col in expected_columns:
    if col not in df.columns:
        df[col] = None  # Fill missing columns with None

# Insert data into Django model
objects = []
# filter out month November
df = df[df["month"] != "November"]
for _, row in df.iterrows():
    # Get or create Foreign Key instances
    state_instance, _ = State.objects.get_or_create(state_name=row["state"])  # Replace with actual field in `State`
    sector_instance, _ = PowerStationSector.objects.get_or_create(name=row["sector"])  # Replace with actual field in `PowerStationSector`
    # print(row.keys())
    obj = PowerStation(
        power_station_name=row["power_station_name"],
        installed_capacity_mw=row["installed_capacity_mw"],
        state=state_instance,
        tentative_generation_during_the_month_mus=row["tentative_generation_during_the_month_mus"] if not pd.isna(row["tentative_generation_during_the_month_mus"]) else None,
        actual_generation_mus=row["actual_generation_mus"],
        domestic_gas_alloted_mmscmd_apm_non_apm_pmt=row["domestic_gas_alloted_mmscmd_apm_non_apm_pmt"],
        domestic_gas_alloted_mmscmd_kgd_six_firm=row["domestic_gas_alloted_mmscmd_kgd_six_firm"],
        domestic_gas_alloted_mmscmd_total=row["domestic_gas_alloted_mmscmd_total"],
        rlng_imported_long_term_contratcs=row["rlng_imported_long_term_contratcs"],
        gas_consumed_supplied_mmscmd_domestic_apm_non_apm_pmt=row["gas_consumed_supplied_mmscmd_domestic_apm_non_apm_pmt"],
        gas_consumed_supplied_mmscmd_domestic_kgd_six_auctioned=row["gas_consumed_supplied_mmscmd_domestic_kgd_six_auctioned"],
        gas_consumed_supplied_mmscmd_domestic_total=row["gas_consumed_supplied_mmscmd_domestic_total"],
        gas_consumed_supplied_mmscmd_rlng_imported_long_term=row["gas_consumed_supplied_mmscmd_rlng_imported_long_term"],
        gas_consumed_supplied_mmscmd_rlng_imported_spot=row["gas_consumed_supplied_mmscmd_rlng_imported_spot"],
        gas_consumed_supplied_mmscmd_rlng_imported_total=row["gas_consumed_supplied_mmscmd_rlng_imported_total"],
        gas_consumed_supplied_mmscmd_total=row["gas_consumed_supplied_mmscmd_total"],
        alternate_fuel_used_kl_naptha=row["alternate_fuel_used_kl_naptha"],
        alternate_fuel_used_kl_hsd=row["alternate_fuel_used_kl_hsd"],
        sector=sector_instance,
        plant_connected=row["plant_connected"],
        month=row["month"],
        year=row["year"],
    )
    objects.append(obj)
# Bulk insert into the database

PowerStation.objects.bulk_create(objects)
print("PowerStation data inserted successfully!")
