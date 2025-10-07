import tableToExcel

names = ['natural_gas_consumption','sectoral_consumption','lng_import','monthly_fuel_reports','natural_gas_gross_net_production']

for name in names:
    print(f"Converting {name} to csv")
    tableToExcel.table_to_csv(name, 'gna_database', 3000, 'aws_data/igx') 