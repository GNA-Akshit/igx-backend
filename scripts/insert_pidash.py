import csv
import os
import sys
import django
from datetime import datetime
from django.utils import timezone

from gas.models import Pidash

# CSV file path
csv_file_path = './scripts/price_index_dashboard_02-07-2025 (1).csv'

# Clear existing data (optional - uncomment if you want to clear first)
# Pidash.objects.all().delete()

# Counter for progress
count = 0
total_rows = 0
batch_size = 100000
objects_to_create = []

# First, count total rows for progress tracking
with open(csv_file_path, 'r', encoding='utf-8') as file:
    total_rows = sum(1 for line in file) - 1  # Subtract 1 for header

print(f"Total rows to process: {total_rows}")

# Convert numeric fields, handling empty strings
def safe_float(value):
    try:
        return float(value) if value and value.strip() else 0.0
    except (ValueError, TypeError):
        return 0.0

def safe_int(value):
    try:
        return int(value) if value and value.strip() else 0
    except (ValueError, TypeError):
        return 0

# Process the CSV file
with open(csv_file_path, 'r', encoding='utf-8') as file:
    csv_reader = csv.DictReader(file)
    
    for row in csv_reader:
        try:
            # Convert date strings to datetime objects with timezone awareness
            trade_date = datetime.strptime(row['pidash_trade_date'], '%Y-%m-%d').date() if row['pidash_trade_date'] else None
            delivery_date = datetime.strptime(row['pidash_delivery_date'], '%Y-%m-%d').date() if row['pidash_delivery_date'] else None
            
            # Handle timezone-aware datetime creation
            if row['pidash_created_date']:
                created_date = timezone.make_aware(datetime.strptime(row['pidash_created_date'], '%Y-%m-%d %H:%M:%S'))
            else:
                created_date = timezone.now()
                
            if row['pidash_updated_date']:
                updated_date = timezone.make_aware(datetime.strptime(row['pidash_updated_date'], '%Y-%m-%d %H:%M:%S'))
            else:
                updated_date = timezone.now()
            
            # Create Pidash object
            pidash = Pidash(
                pidash_trade_date=trade_date,
                pidash_delivery_date=delivery_date,
                pidash_product_name=row['pidash_product_name'] or '',
                pidash_contract=row['pidash_contract'] or '',
                pidash_hub=row['pidash_hub'] or '',
                pidash_state=row['pidash_state'] or '',
                pidash_delivery_point=row['pidash_delivery_point'] or '',
                pidash_gas_category=row['pidash_gas_category'] or '',
                pidash_buy_bid_qty_mmbtu_day=safe_float(row['pidash_buy_bid_qty_mmbtu_day']),
                pidash_sell_bid_qty_mmbtu_day=safe_float(row['pidash_sell_bid_qty_mmbtu_day']),
                pidash_trade_price_rs=safe_float(row['pidash_trade_price_rs']),
                pidash_trade_price_dollar=safe_float(row['pidash_trade_price_dollar']),
                pidash_trade_qty_day=safe_float(row['pidash_trade_qty_day']),
                pidash_schedule_qty=safe_float(row['pidash_schedule_qty']),
                pidash_best_buy_bid_rs=safe_float(row['pidash_best_buy_bid_rs']),
                pidash_best_sell_bid_rs=safe_float(row['pidash_best_sell_bid_rs']),
                pidash_best_buy_bid_dollar=safe_float(row['pidash_best_buy_bid_dollar']),
                pidash_best_sell_bid_dollar=safe_float(row['pidash_best_sell_bid_dollar']),
                pidash_trade_value_inr=safe_float(row['pidash_trade_value_inr']),
                pidash_trade_value_usd=safe_float(row['pidash_trade_value_usd']),
                pidash_created_date=created_date,
                pidash_updated_date=updated_date,
                pidash_st=safe_int(row['pidash_st'])
            )
            
            objects_to_create.append(pidash)
            count += 1
            
            # Bulk insert when batch size is reached
            if len(objects_to_create) >= batch_size:
                Pidash.objects.bulk_create(objects_to_create, ignore_conflicts=True)
                print(f"Processed {count}/{total_rows} records ({(count/total_rows)*100:.1f}%)")
                objects_to_create = []
                
        except Exception as e:
            print(f"Error processing row {count + 1}: {e}")
            print(f"Row data: {row}")
            continue

# Insert remaining objects
if objects_to_create:
    Pidash.objects.bulk_create(objects_to_create, ignore_conflicts=True)

print(f"Successfully inserted {count} records into Pidash model")
print(f"Total records in database: {Pidash.objects.count()}")
