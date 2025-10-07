import traceback
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.core.cache import cache
from gas.auth import send_reset_password_email
from gas.functions import DASHBOARD, api_auth, get_user_from_token
from gas.myigx import get_gixi_data, get_market_data
from gas.models import CBGPlant, CBGPlantRecord, Consumption, IgxOtp, IgxSessionToken, IgxUser, LNGUtilization, MarketTrade, PasswordResetOTP, PasswordResetToken, PowerStation, Production, LNGImport, CGDProgress, LNGTerminal, GasPipeline
import datetime
from django.db import models
from django.db.models import Sum
from django.utils import timezone
from datetime import timedelta
import uuid
import random
from django.contrib.auth.hashers import make_password
from django.core.mail import send_mail
from django.conf import settings

# Toggle this variable to enable or disable cache
USE_CACHE = False


def parse_date(date_str):
    """
    Parses a date string in the format "month_year" (e.g., "april_2023") 
    and returns a tuple (month, year).
    """
    if date_str:
        month_str, year_str = date_str.split('_')
        month = datetime.datetime.strptime(month_str.capitalize(), '%B').month  # Convert month name to month number
        year = int(year_str)
        return (month, year)
    return (None, None)

### 1. API for Consumption Data
@api_auth(access_key=DASHBOARD)
@api_view(['GET'])
def getConsumptionData(request):
    """
    API to get the Consumption data.
    """
    # Get query parameters
    start_date = request.GET.get('start_date')  # Expected format: april_2023
    end_date = request.GET.get('end_date')      # Expected format: august_2023
    sector_name = request.GET.get('sector_name')

    # Parse the start_date and end_date
    start_month, start_year = parse_date(start_date)
    end_month, end_year = parse_date(end_date)

    # Generate a unique cache key
    cache_key = f"consumption_data_{start_date}_{end_date}_{sector_name}"

    # Initialize the result as None
    consumption_data = None

    if USE_CACHE:
        # Try to fetch the data from the cache
        consumption_data = cache.get(cache_key)

    if consumption_data is None:  # If not cached or cache is disabled, query the database
        filters = {}

        if start_year:
            filters['year__gte'] = start_year
        if end_year:
            filters['year__lte'] = end_year
        if start_month:
            filters['month__gte'] = start_month
        if end_month:
            filters['month__lte'] = end_month
        if sector_name:
            filters['sector__sector_name'] = sector_name

        # Query the data with filtering
        consumption_data = list(Consumption.objects.filter(**filters).values(
            'sector__sector_name', 'month', 'year', 'domestic_consumption', 'rlng_consumption', 'sector__sector_type__sector_type'
        ).annotate(
            total_consumption=models.F('domestic_consumption') + models.F('rlng_consumption')
        )
        )

        # Cache the data if caching is enabled
        if USE_CACHE:
            cache.set(cache_key, consumption_data, timeout=3600*24)

    # Return the response
    return Response(consumption_data)
@api_auth(access_key=DASHBOARD) 
### 2. API for Production Data
@api_view(['GET'])
def getProductionData(request):
    """
    API to get the Production data.
    """
    # Get query parameters
    start_date = request.GET.get('start_date')  # Expected format: january_2021
    end_date = request.GET.get('end_date')      # Expected format: june_2023
    state_name = request.GET.get('state_name')

    # Parse the start_date and end_date
    start_month, start_year = parse_date(start_date)
    end_month, end_year = parse_date(end_date)

    # Generate a unique cache key
    cache_key = f"production_data_{start_date}_{end_date}_{state_name}"

    # Initialize the result as None
    production_data = None

    if USE_CACHE:
        # Try to fetch the data from the cache
        production_data = cache.get(cache_key)

    if production_data is None:  # If not cached or cache is disabled, query the database
        filters = {}

        if start_year:
            filters['year__gte'] = start_year
        if end_year:
            filters['year__lte'] = end_year
        if start_month:
            filters['month__gte'] = start_month
        if end_month:
            filters['month__lte'] = end_month
        if state_name:
            filters['state__state_name'] = state_name

        # Query the data with filtering
        production_data = list(Production.objects.filter(**filters).values(
            'state__state_name',
            'state__state_acr', 'month', 'year', 'production_type__production_type', 
            'production_location_type', 'value'
        ))

        # Cache the data if caching is enabled
        if USE_CACHE:
            cache.set(cache_key, production_data, timeout=3600*24)

    # Return the response
    return Response(production_data)

### 3. API for LNGImport Data
@api_auth(access_key=DASHBOARD)

@api_view(['GET'])
def getLNGImportData(request):
    """
    API to get the LNGImport data.
    """
    # Get query parameters
    start_date = request.GET.get('start_date')  # Expected format: march_2021
    end_date = request.GET.get('end_date')      # Expected format: july_2023

    # Parse the start_date and end_date
    start_month, start_year = parse_date(start_date)
    end_month, end_year = parse_date(end_date)

    # Generate a unique cache key
    cache_key = f"lng_import_data_{start_date}_{end_date}"

    # Initialize the result as None
    lng_import_data = None

    if USE_CACHE:
        # Try to fetch the data from the cache
        lng_import_data = cache.get(cache_key)

    if lng_import_data is None:  # If not cached or cache is disabled, query the database
        filters = {}

        if start_year:
            filters['year__gte'] = start_year
        if end_year:
            filters['year__lte'] = end_year
        if start_month:
            filters['month__gte'] = start_month
        if end_month:
            filters['month__lte'] = end_month

        # Query the data with filtering
        lng_import_data = list(LNGImport.objects.filter(**filters).values(
            'month', 'year', 'mmt', 'mmscm', 'million_usd', 'rs_crore'
        ))

        # Cache the data if caching is enabled
        if USE_CACHE:
            cache.set(cache_key, lng_import_data, timeout=3600*24)

    # Return the response
    return Response(lng_import_data)
@api_auth(access_key=DASHBOARD)

@api_view(['GET'])
def getPowerStationsData(request):
    """
    API to get the list of power stations.
    Optional query parameters:
    - state (id of the state)
    - sector (id of the sector)
    - month
    - year
    """
    # Get query parameters
    state_id = request.GET.get('state')
    sector_id = request.GET.get('sector')
    month = request.GET.get('month')
    year = request.GET.get('year')
    
    # Generate cache key
    cache_key = f"power_stations_{state_id}_{sector_id}_{month}_{year}"

    # Check cache
    power_station_data = cache.get(cache_key) if USE_CACHE else None

    if power_station_data is None:
        # Build filters
        filters = {}
        if state_id:
            filters['state_id'] = state_id
        if sector_id:
            filters['sector_id'] = sector_id
        if month:
            filters['month'] = month
        if year:
            filters['year'] = year
        power_station_data = list(PowerStation.objects.filter(**filters).values(
'power_station_name',
            'installed_capacity_mw',
            'state__state_name',
            'state__state_acr',
            'sector__name',  # Updated to match the PowerStationSector model
            'tentative_generation_during_the_month_mus',  # Exact name from model
            'actual_generation_mus',
            'domestic_gas_alloted_mmscmd_total',
            'rlng_imported_long_term_contratcs',
            'gas_consumed_supplied_mmscmd_domestic_total',
            'gas_consumed_supplied_mmscmd_rlng_imported_long_term',
            'gas_consumed_supplied_mmscmd_rlng_imported_spot',
            'gas_consumed_supplied_mmscmd_total',
            'alternate_fuel_used_kl_naptha',
            'alternate_fuel_used_kl_hsd',
            'plant_connected',
            'month',
            'year'
        ))

        # Cache data for faster access next time (optional)
        if USE_CACHE:
            cache.set(cache_key, power_station_data, timeout=3600 * 24)

    # Return the response
    return Response(power_station_data)





import calendar
from django.db.models import Sum
from rest_framework.decorators import api_view
from rest_framework.response import Response
from gas.models import Consumption, Production, LNGImport

@api_view(['GET'])
def verify_token(request):
    token = request.headers.get('Authorization')
    if token:
        try:
            user = IgxSessionToken.objects.get(igx_session_token=token).igx_user

            return Response({
                'status': True,
                'user': user.username
            })
        except :
            return Response({
                'status': False,
                'error': 'Invalid token'
            })
    return Response({
        'status': False,
        'error': 'Token not provided'
    })
    

@api_view(['GET'])
def getDashboardData(request):
    """
    API to fetch data for the dashboard for September and August of the year 2024,
    dividing values by the number of days in each month.
    """
    months = ['August', 'September']
    year = 2024  # Explicit year filter

    data = []

    for month in months:
        # Get the number of days in the month
        month_index = list(calendar.month_name).index(month)  # Convert month name to index
        days_in_month = calendar.monthrange(year, month_index)[1]

        # Filter and aggregate consumption data for the given month and year
        consumption_data = Consumption.objects.filter(month=month, year=year).aggregate(
            domestic_sum=Sum('domestic_consumption'),
            rlng_sum=Sum('rlng_consumption')
        )
        
        # Filter and aggregate production data for the given month and year
        net_production_data = Production.objects.filter(month=month, year=year,production_type__production_type = 'Net Production' ).aggregate(
            total_production=Sum('value')
        )
        gross_production_data = Production.objects.filter(month=month, year=year,production_type__production_type = 'Gross Production' ).aggregate(
            total_production=Sum('value')
        )
        
        # Filter and aggregate LNG import data for the given month and year
        lng_import_data = LNGImport.objects.filter(month=month, year=year).aggregate(
            total_mmscm=Sum('mmscm')
        )

        # Append the aggregated and normalized data to the result
        data.append({
            'month': month,
            'year': year,
            'consumption': ((consumption_data['domestic_sum'] or 0) + 
                            (consumption_data['rlng_sum'] or 0)) / days_in_month,
            'net_production': (net_production_data['total_production'] or 0) / days_in_month,
            'gross_production': (gross_production_data['total_production'] or 0) / days_in_month,
            'lng_import': (lng_import_data['total_mmscm'] or 0) / days_in_month,
        })
        print (data)

    return Response(data)


@api_auth(access_key=DASHBOARD)
@api_view(['GET'])
def getMarketData(request):
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    market_data = get_market_data(start_date, end_date)
    return Response(market_data)

@api_auth(access_key=DASHBOARD)
@api_view(['GET'])
def getGixiData(request):
    gixi_data = get_gixi_data()
    return Response(gixi_data)

def generate_otp():
    """Generate a 6-digit OTP"""
    return ''.join([str(random.randint(0, 9)) for _ in range(6)])

@api_view(['POST'])
def send_reset_otp(request):
    """Send OTP for password reset"""
    email = request.data.get('email')
    
    if not email:
        return Response({
            'status': False,
            'message': 'Email is required'
        })

    try:
        user = IgxUser.objects.get(email=email)
        
        # Generate OTP and OTP ID
        otp = generate_otp()
        otp_id = str(uuid.uuid4())
        
        # Create OTP record
        PasswordResetOTP.objects.create(
            user=user,
            otp=otp,
            otp_id=otp_id,
            expires_at=timezone.now() + timedelta(minutes=10)
        )

        # Send email with OTP
        send_reset_password_email(email, otp)

        return Response({
            'status': True,
            'message': 'OTP sent successfully',
            'otpId': otp_id
        })

    except IgxUser.DoesNotExist:
        return Response({
            'status': False,
            'message': 'No account found with this email'
        })
    except Exception as e:
        print(traceback.format_exc())
        print (e)
        return Response({
            'status': False,
            'message': 'Failed to send OTP'
        })

@api_view(['POST'])
def verify_reset_otp(request):
    """Verify OTP and generate reset token"""
    otp = request.data.get('otp')
    otp_id = request.data.get('otpId')

    if not otp or not otp_id:
        return Response({
            'status': False,
            'message': 'OTP and OTP ID are required'
        })

    try:
        otp_record = PasswordResetOTP.objects.get(
            otp_id=otp_id,
            otp=otp,
            is_used=False,
            expires_at__gt=timezone.now()
        )

        # Mark OTP as used
        otp_record.is_used = True
        otp_record.save()

        # Generate reset token
        reset_token = str(uuid.uuid4())
        
        # Create reset token record
        PasswordResetToken.objects.create(
            user=otp_record.user,
            reset_token=reset_token,
            expires_at=timezone.now() + timedelta(minutes=30)
        )

        return Response({
            'status': True,
            'message': 'OTP verified successfully',
            'resetToken': reset_token
        })

    except PasswordResetOTP.DoesNotExist:
        return Response({
            'status': False,
            'message': 'Invalid or expired OTP'
        })

@api_view(['POST'])
def reset_password(request):
    """Reset password using reset token"""
    reset_token = request.data.get('resetToken')
    new_password = request.data.get('newPassword')

    if not reset_token or not new_password:
        return Response({
            'status': False,
            'message': 'Reset token and new password are required'
        })

    try:
        token_record = PasswordResetToken.objects.get(
            reset_token=reset_token,
            is_used=False,
            expires_at__gt=timezone.now()
        )

        # Update password
        user = token_record.user
        user.password = make_password(new_password)
        user.save()

        # Mark token as used
        token_record.is_used = True
        token_record.save()

        return Response({
            'status': True,
            'message': 'Password reset successfully'
        })

    except PasswordResetToken.DoesNotExist:
        return Response({
            'status': False,
            'message': 'Invalid or expired reset token'
        })

@api_auth(access_key=DASHBOARD)
@api_view(['GET'])
def getCGDProgressData(request):
    """
    API to get all CGD Progress data.
    """
    # Generate a unique cache key
    cache_key = "cgd_progress_data"

    # Initialize the result as None
    cgd_progress_data = None

    if USE_CACHE:
        # Try to fetch the data from the cache
        cgd_progress_data = cache.get(cache_key)

    if cgd_progress_data is None:  # If not cached or cache is disabled, query the database
        # Query all data from CGDProgress model
        cgd_progress_data = CGDProgress.objects.all().values()

        # Cache the data if caching is enabled
        if USE_CACHE:
            cache.set(cache_key, cgd_progress_data, timeout=3600*24)

    # Return the response
    return Response(cgd_progress_data)

@api_auth(access_key=DASHBOARD)
@api_view(['GET'])
def getLNGTerminalData(request):
    """
    API to get all LNG Terminal data.
    """
    # Generate a unique cache key   
    cache_key = "lng_terminal_data"

    # Initialize the result as None
    lng_terminal_data = None

    if USE_CACHE:
        # Try to fetch the data from the cache
        lng_terminal_data = cache.get(cache_key)

    if lng_terminal_data is None:  # If not cached or cache is disabled, query the database
        # Query all data from LNGTerminal model
        lng_terminal_data = LNGTerminal.objects.all().values()

        # Cache the data if caching is enabled
        if USE_CACHE:
            cache.set(cache_key, lng_terminal_data, timeout=3600*24)

    # Return the response
    return Response(lng_terminal_data)

@api_auth(access_key=DASHBOARD)
@api_view(['GET'])
def getGasPipelineData(request):
    """
    API to get all Gas Pipeline data.
    """
    # Generate a unique cache key
    cache_key = "gas_pipeline_data"

    # Initialize the result as None
    gas_pipeline_data = None

    if USE_CACHE:
        # Try to fetch the data from the cache
        gas_pipeline_data = cache.get(cache_key)

    if gas_pipeline_data is None:  # If not cached or cache is disabled, query the database
        # Query all data from GasPipeline model
        gas_pipeline_data = GasPipeline.objects.all().values()

        # Cache the data if caching is enabled
        if USE_CACHE:
            cache.set(cache_key, gas_pipeline_data, timeout=3600*24)

    # Return the response
    return Response(gas_pipeline_data)

@api_auth(access_key=DASHBOARD)
@api_view(['GET'])
def getMarketTradeData(request):
    """
    API to get all Market Trade data.
    """
    # Generate a unique cache key
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')

    market_trade_data = MarketTrade.objects.filter(trade_date__range=(start_date, end_date)).values()
    return Response(market_trade_data)


@api_auth(access_key=DASHBOARD)
@api_view(['GET'])
def getCBGPlantRecordData(request):
    """
    API to get all CBG Plant Record data.
    """
    # Generate a unique cache key
    cache_key = "cbg_plant_record_data"

    # Initialize the result as None
    cbg_plant_record_data = None

    if USE_CACHE:
        # Try to fetch the data from the cache
        cbg_plant_record_data = cache.get(cache_key)

    if cbg_plant_record_data is None:  # If not cached or cache is disabled, query the database
        # Query all data from CBGPlantRecord model
        cbg_plant_record_data = CBGPlantRecord.objects.all().values()

        # Cache the data if caching is enabled
        if USE_CACHE:
            cache.set(cache_key, cbg_plant_record_data, timeout=3600*24)

    # Return the response
    return Response(cbg_plant_record_data)


@api_auth(access_key=DASHBOARD)
@api_view(['GET'])
def getLNGUtilizationData(request):
    """
    API to get all LNG Utilization data.
    """
    # Generate a unique cache key   
    cache_key = "lng_utilization_data"

    # Initialize the result as None
    lng_terminal_data = None

    if USE_CACHE:
        # Try to fetch the data from the cache
        lng_terminal_data = cache.get(cache_key)

    if lng_terminal_data is None:  # If not cached or cache is disabled, query the database
        # Query all data from LNGUtilization model
        lng_terminal_data = LNGUtilization.objects.all().values()

        # Cache the data if caching is enabled
        if USE_CACHE:
            cache.set(cache_key, lng_terminal_data, timeout=3600*24)

    # Return the response
    return Response(lng_terminal_data)


@api_auth(access_key=DASHBOARD)
@api_view(['GET'])
def getCBGGobardhan(request):
    """
    API to get all CBG Gobardhan data.
    """
    # Generate a unique cache key
    cache_key = "cbg_gobardhan_data"

    # Initialize the result as None
    cbg_gobardhan_data = None

    if USE_CACHE:
        # Try to fetch the data from the cache
        cbg_gobardhan_data = cache.get(cache_key)

    if cbg_gobardhan_data is None:  # If not cached or cache is disabled, query the database
        # Query all data from CBGPlant model
        cbg_gobardhan_data = CBGPlant.objects.all().values()

        # Cache the data if caching is enabled
        if USE_CACHE:
            cache.set(cache_key, cbg_gobardhan_data, timeout=3600*24)

    # Return the response
    return Response(cbg_gobardhan_data)

