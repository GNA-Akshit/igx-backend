import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "igx.settings")
django.setup()

from gas.models import PowerStation, State, PowerStationSector  # Change 'your_app' to your actual Django app name
from aws_insertion import  consumption, lng, production, power_station



