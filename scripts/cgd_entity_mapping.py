# Paste this entire block into the Django shell

from gas.models import CGDProgress # <-- IMPORTANT: Change 'your_app_name' to your actual app's name

print("Starting entity name normalization...")

# This mapping dictionary contains the original names and the clean, canonical names.
ENTITY_MAP = {
    'GAIL Gas Limited': 'GAIL Gas Limited',
    'Rajasthan State Gas Limited': 'Rajasthan State Gas Limited',
    'Torrent Gas Limited': 'Torrent Gas', # Mapped
    'Bhagyanagar Gas Limited': 'Bhagyanagar Gas Limited',
    'Indian-Oil Adani Gas Private Limited': 'Indian Oil-Adani Gas Private Limited',
    'Central UP Gas Limited': 'Central UP Gas Limited',
    'Adani Total Gas Limited': 'Adani Total Gas Limited',
    'Gujarat Gas Limited': 'Gujarat Gas Limited',
    'Jay Madhok Energy Private Limited led Consortium': 'Jay Madhok Energy Private Limited led Consortium',
    'Mahanagar Gas Limited': 'Mahanagar Gas Limited',
    'Haridwar Natural Gas Private Limited': 'Haridwar Natural Gas Private Limited',
    'Godavari Gas Private Limited': 'Godavari Gas Private Limited',
    'Megha City Gas Distribution Private Limited': 'Megha City Gas Distribution Private Limited',
    'Bharat Petroleum Corporation Limited': 'Bharat Petroleum Corporation Limited',
    'Sabarmati Gas Limited': 'Sabarmati Gas Limited',
    'Goa Natural Gas Private Limited': 'Goa Natural Gas Private Limited',
    'IRM Energy\xa0 Limited': 'IRM Energy Limited', # Mapped
    'Unison Enviro Private Limited': 'Unison Enviro Private Limited',
    'Indraprastha Gas Limited': 'Indraprastha Gas Limited',
    'Naveriya Gas Private Limited': 'Naveriya Gas Private Limited',
    'Bharat Petroleum Corporation\nLimited': 'Bharat Petroleum Corporation Limited', # Mapped
    'IMC Limited': 'IMC Limited',
    'HPOIL Gas Private Limited': 'HPOIL Gas Private Limited',
    'Bagpat Green Energy Private Limited': 'Bagpat Green Energy Private Limited',
    'Indian Oil Corporation Limited': 'Indian Oil Corporation Limited',
    'Purba Bharti Gas Private Limited': 'Purba Bharti Gas Private Limited',
    'Think Gas Begusarai Private Limited': 'Think Gas Begusarai Private Limited',
    'HCG (KCE) Private Limited': 'HCG (KCE) Private Limited',
    'Haryana City Gas (KCE) Private Limited': 'Haryana City Gas (KCE) Private Limited',
    'Hindustan Petroleum Corporation Limited': 'Hindustan Petroleum Corporation Limited',
    'Maharashtra Natural Gas Limited': 'Maharashtra Natural Gas Limited',
    'Think Gas Bhopal Private Limited': 'Think Gas Bhopal Private Limited',
    'East Coast Natural Gas Private Limited': 'East Coast Natural Gas Private Limited',
    'Think Gas Ludhiana Private Limited': 'Think Gas Ludhiana Private Limited',
    'AGP CGD India Private Limited': 'AGP CGD India Private Limited',
    'Torrent Gas Jaipur Private Limited': 'Torrent Gas Jaipur Private Limited',
    'Dholpur CGD Private Limited': 'Dholpur CGD Private Limited',
    'Torrent Gas Chennai Private Limited': 'Torrent Gas Chennai Private Limited',
    'Tripura Natural Gas Company Limited': 'Tripura Natural Gas Company Limited',
    'Green Gas Limited': 'Green Gas Limited',
    'AGP City Gas Private Limited': 'AGP City Gas Private Limited',
    'North East Gas Distribution Private Limited': 'North East Gas Distribution Private Limited',
    'HCG Raipur Private Limited': 'HCG Raipur Private Limited',
    'Gasonet Services (HP) Limited': 'Gasonet Services (HP) Limited',
    'Think Gas Himachal Private Limited': 'Think Gas Himachal Private Limited',
    'Sholagasco Private Limited': 'Sholagasco Private Limited',
    'HCG Nagpur Private Limited': 'HCG Nagpur Private Limited',
    'Gasonet Services (RJ) Limited': 'Gasonet Services (RJ) Limited',
    'Gasonet Services (UK) Limited': 'Gasonet Services (UK) Limited',
    'GAIL (India) Limited': 'GAIL (India) Limited',
    'Charotar Gas Sahakari Mandali Limited': 'Charotar Gas Sahakari Mandali Limited',
    'Haryana City Gas Distribution (Bhiwadi) Limited': 'Haryana City Gas Distribution Limited', # Mapped
    'Haryana City Gas Distribution Limited': 'Haryana City Gas Distribution Limited',
    'Aavantika Gas Limited': 'Aavantika Gas Limited',
    'Bengal Gas Company Limited': 'Bengal Gas Company Limited',
    'Assam Gas Company Limited': 'Assam Gas Company Limited',
    'Vadodara Gas\xa0 Limited': 'Vadodara Gas Limited', # Mapped
    'HCG Yanam Private Limited': 'HCG Yanam Private Limited',
    'Consortium of BPCL & OIL\nIndia Ltd': 'Consortium of BPCL & OIL India Ltd', # Mapped
    'Consortium of HCG (KCE) Private Limited & Others': 'Consortium of HCG (KCE) Private Limited & Others',
    'Tripura Natural Gas Company\nLimited': 'Tripura Natural Gas Company Limited', # Mapped
    'Torrent Gas Private Limited': 'Torrent Gas', # Mapped
    'Indian Oil-Adani Gas Private Limited': 'Indian Oil-Adani Gas Private Limited',
    'Haryana City Gas (KCE) Private\nLimited': 'Haryana City Gas (KCE) Private Limited', # Mapped
    'Think Gas Bhopal Private\nLimited': 'Think Gas Bhopal Private Limited', # Mapped
    'Torrent Gas\xa0 Moradabad Limited': 'Torrent Gas Moradabad Limited', # Mapped
    'Consortium of HCG (KCE)\nPrivate Limited & Others': 'Consortium of HCG (KCE) Private Limited & Others', # Mapped
    'Hindustan Petroleum\nCorporation Limited': 'Hindustan Petroleum Corporation Limited', # Mapped
    'Ishar Gas Jalandhar Private Limited': 'Ishar Gas Jalandhar Private Limited',
    'Haridwar Natrural Gas Private\nLimited': 'Haridwar Natural Gas Private Limited', # Mapped
    'IRM Energy Limited': 'IRM Energy Limited',
    'Megha City Gas Distribution\nPrivate Limited': 'Megha City Gas Distribution Private Limited', # Mapped
    'Torrent Gas Moradabad Limited': 'Torrent Gas Moradabad Limited',
    'Vadodara Gas Limited': 'Vadodara Gas Limited',
    'Consortium of BPCL & OIL India\nLtd': 'Consortium of BPCL & OIL India Ltd', # Mapped
    'Haridwar Natrural Gas Private Limited': 'Haridwar Natural Gas Private Limited'
}

# This list will hold the records that need to be updated.
records_to_update = []

# Iterate over all records in the database
for record in CGDProgress.objects.all():
    original_name = record.authorized_entity
    # Find the canonical name from the map. If it's not in the map, use the original name.
    canonical_name = ENTITY_MAP.get(original_name, original_name)
    # If the name has changed, update the object and add it to our list.
    if original_name != canonical_name:
        record.authorized_entity = canonical_name
        records_to_update.append(record)
        print(f"QUEUED: '{original_name}'  -->  '{canonical_name}'")

# Update all modified records in a single, efficient database query.
if records_to_update:
    CGDProgress.objects.bulk_update(records_to_update, ['authorized_entity'])
    print(f"\nSuccessfully updated {len(records_to_update)} records in the database.")
else:
    print("\nNo records needed updating. All entity names are already canonical.")



print("Starting final data cleanup script...")

# This map targets the specific inconsistencies found in the last analysis.
# The keys are the names with errors (like extra spaces), and the values are the corrected, canonical names.
FINAL_CLEANUP_MAP = {
    'IRM Energy  Limited': 'IRM Energy Limited',
    'Torrent Gas  Moradabad Limited': 'Torrent Gas Moradabad Limited',
    'Vadodara Gas  Limited': 'Vadodara Gas Limited',
}

# This list will hold the records that need to be updated.
records_to_update = []
total_records_scanned = 0

# Iterate over all records in the database
for record in CGDProgress.objects.all():
    total_records_scanned += 1
    original_name = record.authorized_entity
    # Check if the current entity name is one of the ones that needs fixing.
    if original_name in FINAL_CLEANUP_MAP:
        # Get the corrected name from our map.
        corrected_name = FINAL_CLEANUP_MAP[original_name]
        # Update the object in memory and add it to our list for bulk update.
        record.authorized_entity = corrected_name
        records_to_update.append(record)
        print(f"QUEUED: '{original_name}'  -->  '{corrected_name}'")

# Update all modified records in a single, efficient database query.
if records_to_update:
    CGDProgress.objects.bulk_update(records_to_update, ['authorized_entity'])
    print(f"\nScan complete. Scanned {total_records_scanned} records.")
    print(f"Successfully fixed {len(records_to_update)} records in the database.")
else:
    print(f"\nScan complete. Scanned {total_records_scanned} records.")
    print("No records needed fixing. All names are already clean.")

