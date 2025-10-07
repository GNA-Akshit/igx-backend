import os
import pandas as pd
try:
    from .aws_keyspace_conn import DataExtraction
except ImportError:
    from aws_keyspace_conn import DataExtraction

def fetch_data_in_batches(query, batch_size=3000):
    result_set = DataExtraction.execute_query(query)
    rows = []
    for i, row in enumerate(result_set):
        rows.append(getattr(row, "_asdict", lambda: dict(row))())
        if (i + 1) % batch_size == 0:
            yield rows
            rows = []
    if rows:
        yield rows

def table_to_csv(table_name, keyspace_name='gna_database', batch_size=3000, folder_name='csv'):
    query = f"SELECT * FROM {keyspace_name}.{table_name}"
    first_batch = True
    os.makedirs(folder_name, exist_ok=True)
    csv_file = folder_name + "/" + table_name + ".csv"

    for batch in fetch_data_in_batches(query, batch_size):
        df = pd.DataFrame(batch)
        if first_batch:
            df.to_csv(csv_file, index=False, mode='w', header=True)  # Write header for the first batch
            first_batch = False
        else:
            df.to_csv(csv_file, index=False, mode='a', header=False)  # Append without header

if __name__ == '__main__':
    table_name = 'npp_daily_generation'
    keyspace_name = 'gna_database'
    batch_size = 30000
    table_to_csv(table_name, keyspace_name=keyspace_name, batch_size=batch_size)
