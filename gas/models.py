from django.db import models
from uuid import uuid4
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth.models import AbstractUser
from django.db import models
from uuid import uuid4
from django.db.models import Case, When

class SectorType(models.Model):
    id = models.AutoField(primary_key=True)
    sector_type = models.CharField(max_length=100)

    def __str__(self):
        return self.sector_type

class Sector(models.Model):
    id = models.AutoField(primary_key=True)
    sector_name = models.CharField(max_length=100)
    sector_type = models.ForeignKey(SectorType, on_delete=models.CASCADE)

    def __str__(self):
        return self.sector_name

class Consumption(models.Model):
    id = models.AutoField(primary_key=True)
    sector = models.ForeignKey(Sector, on_delete=models.CASCADE)
    month = models.CharField(max_length=20) 
    year = models.IntegerField()
    domestic_consumption = models.FloatField()
    rlng_consumption = models.FloatField()
    class Meta:
        # Month Ordering (e.g., January, February, March, etc.)
        # ordering = ['year', 'month']
        ordering = [
        'year',
        Case(
            When(month="January", then=1),
            When(month="February", then=2),
            When(month="March", then=3),
            When(month="April", then=4),
            When(month="May", then=5),
            When(month="June", then=6),
            When(month="July", then=7),
            When(month="August", then=8),
            When(month="September", then=9),
            When(month="October", then=10),
            When(month="November", then=11),
            When(month="December", then=12),
            default=13,  # Handles invalid or unexpected month values
            output_field=models.IntegerField()
        )
    ]        

    def __str__(self):
        return f'{self.sector.sector_name} {self.year} {self.month}'

class State(models.Model):
    id = models.AutoField(primary_key=True)
    state_name = models.CharField(max_length=100)
    state_acr = models.CharField(max_length=10, blank=True)

    def __str__(self):
        return self.state_name

class ProductionType(models.Model):
    id = models.AutoField(primary_key=True)
    production_type = models.CharField(max_length=50)

    def __str__(self):
        return self.production_type

class Production(models.Model):
    id = models.AutoField(primary_key=True)
    aws_id = models.CharField(max_length=254, unique=True, blank=True, null=True)
    state = models.ForeignKey(State, on_delete=models.CASCADE)
    month = models.CharField(max_length=20)  # Keeping month as a CharField, you can change to DateField if preferred
    year = models.IntegerField()
    value = models.FloatField()
    production_type = models.ForeignKey(ProductionType, on_delete=models.CASCADE)
    production_location_type = models.CharField(max_length=50)  # e.g., Onshore, Offshore
    class Meta:
        # Month Ordering (e.g., January, February, March, etc.)
        # ordering = ['year', 'month']
        ordering = [
        'year',
        Case(
            When(month="January", then=1),
            When(month="February", then=2),
            When(month="March", then=3),
            When(month="April", then=4),
            When(month="May", then=5),
            When(month="June", then=6),
            When(month="July", then=7),
            When(month="August", then=8),
            When(month="September", then=9),
            When(month="October", then=10),
            When(month="November", then=11),
            When(month="December", then=12),
            default=13,  # Handles invalid or unexpected month values
            output_field=models.IntegerField()
        )
    ]        

    def __str__(self):
        return f'{self.state.state_name} {self.year} {self.month} - {self.value}'

class LNGImport(models.Model):
    id = models.AutoField(primary_key=True)
    month = models.CharField(max_length=20)  # E.g., "April"
    year = models.IntegerField()

    # Fields for different import metrics
    mmt = models.FloatField()  # Million Metric Tons (MMT)
    mmscm = models.FloatField()  # Million Standard Cubic Meters (MMSCM)
    million_usd = models.FloatField()  # Million USD
    rs_crore = models.FloatField()  # Rs Crore (INR)
    class Meta:
        # Month Ordering (e.g., January, February, March, etc.)
        # ordering = ['year', 'month']
        ordering = [
        'year',
        Case(
            When(month="January", then=1),
            When(month="February", then=2),
            When(month="March", then=3),
            When(month="April", then=4),
            When(month="May", then=5),
            When(month="June", then=6),
            When(month="July", then=7),
            When(month="August", then=8),
            When(month="September", then=9),
            When(month="October", then=10),
            When(month="November", then=11),
            When(month="December", then=12),
            default=13,  # Handles invalid or unexpected month values
            output_field=models.IntegerField()
        )
    ]        

    def __str__(self):
        return f'LNG Import - {self.month} {self.year}'

class PowerStationSector(models.Model):
    name = models.CharField(max_length=254)
    
class PowerStation(models.Model):
    id = models.AutoField(primary_key=True)
    
    power_station_name = models.CharField(max_length=254)
    installed_capacity_mw = models.FloatField()
    
    state = models.ForeignKey(State, on_delete=models.CASCADE)
    
    # Tentative generation during the month
    tentative_generation_during_the_month_mus = models.FloatField()
    actual_generation_mus = models.FloatField(null=True, blank=True)
    
    # Domestic gas allotted in MMSCMD
    domestic_gas_alloted_mmscmd_apm_non_apm_pmt = models.FloatField()
    domestic_gas_alloted_mmscmd_kgd_six_firm = models.FloatField()
    domestic_gas_alloted_mmscmd_total = models.FloatField()
    
    # RLNG imported long-term contracts
    rlng_imported_long_term_contratcs = models.FloatField()
    
    # Gas consumed/supplied in MMSCMD (Domestic, RLNG, etc.)
    gas_consumed_supplied_mmscmd_domestic_apm_non_apm_pmt = models.FloatField()
    gas_consumed_supplied_mmscmd_domestic_kgd_six_auctioned = models.FloatField()  # Newly added field
    gas_consumed_supplied_mmscmd_domestic_total = models.FloatField()  # Corrected field name (was mistyped earlier)
    
    gas_consumed_supplied_mmscmd_rlng_imported_long_term = models.FloatField()
    gas_consumed_supplied_mmscmd_rlng_imported_spot = models.FloatField()
    gas_consumed_supplied_mmscmd_rlng_imported_total = models.FloatField()
    gas_consumed_supplied_mmscmd_total = models.FloatField()
    
    # Alternate fuels used (Naptha and HSD in KL)
    alternate_fuel_used_kl_naptha = models.FloatField()
    alternate_fuel_used_kl_hsd = models.FloatField()
    
    # Sector type and plant connection status
    sector = models.ForeignKey(PowerStationSector, on_delete=models.CASCADE)
    plant_connected = models.CharField(max_length=254)
    
    # Time details (Month, Year)
    month = models.CharField(max_length=20)
    year = models.IntegerField()


    class Meta:
        # Month Ordering (e.g., January, February, March, etc.)
        # ordering = ['year', 'month']
        ordering = [
        'year',
        Case(
            When(month="January", then=1),
            When(month="February", then=2),
            When(month="March", then=3),
            When(month="April", then=4),
            When(month="May", then=5),
            When(month="June", then=6),
            When(month="July", then=7),
            When(month="August", then=8),
            When(month="September", then=9),
            When(month="October", then=10),
            When(month="November", then=11),
            When(month="December", then=12),
            default=13,  # Handles invalid or unexpected month values
            output_field=models.IntegerField()
        )
    ]        
    def __str__(self):
        return f'{self.power_station_name} ({self.month} {self.year})'
    





class IgxUser(AbstractUser):
    email = models.EmailField(unique=True)
    isBanned = models.BooleanField(default=False)
    username = models.CharField(max_length=254, unique=True, blank=True, null=True)
    igx_accesses = models.ManyToManyField('IgxAccessType', related_name='IgxUser_set', blank=True)

    # Additional fields for registration
    full_name = models.CharField(max_length=254, blank=True, null=True)
    company = models.CharField(max_length=254, blank=True, null=True)
    designation = models.CharField(max_length=254, blank=True, null=True)
    phone = models.CharField(max_length=15, blank=True, null=True)  # Assuming phone numbers are unique

    def save(self, *args, **kwargs):
        # Check if the password is already hashed to avoid re-hashing
        if self.password and not self.password.startswith('pbkdf2_'):
            self.set_password(self.password)  # Hash the password

        super(IgxUser, self).save(*args, **kwargs)

    def create_session_token(self):
        token = str(uuid4())
        new_token = IgxSessionToken.objects.create(igx_user=self, igx_session_token=token)
        return new_token

    def __str__(self):
        return self.email




class IgxSessionToken(models.Model):
    igx_user = models.ForeignKey(IgxUser, on_delete=models.CASCADE)
    igx_session_token = models.CharField(max_length=254, unique=True)
    igx_created_on = models.DateTimeField(auto_now_add=True)
    igx_is_valid = models.BooleanField(default=True)

    def create_token(self):
        token = str(uuid4())
        self.igx_session_token = token
        self.save()
        return token

    def invalidate_token(self):
        self.igx_is_valid = False
        self.save()
        return self.igx_is_valid

    def __str__(self):
        return self.igx_user.username


class IgxAccessType(models.Model):
    igx_access_type = models.CharField(max_length=254)
    igx_key = models.CharField(max_length=254)
    igx_created_at = models.DateTimeField(auto_now_add=True)
    igx_is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.igx_access_type


class IgxUnauthorizedRequestAttempt(models.Model):
    igx_user_content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    igx_user_object_id = models.PositiveIntegerField()
    igx_user = GenericForeignKey('igx_user_content_type', 'igx_user_object_id')

    igx_ip = models.GenericIPAddressField()
    igx_created_at = models.DateTimeField(auto_now_add=True)
    igx_access = models.ForeignKey(IgxAccessType, on_delete=models.CASCADE, blank=True, null=True)
    igx_description = models.TextField(blank=True, null=True)
    igx_type_choices = (
        ('api', 'API'),
        ('tabs', 'Tabs'),
        ('others', 'Others')
    )
    igx_type = models.CharField(max_length=254, choices=igx_type_choices)


class IgxApiRequest(models.Model):
    igx_user_content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    igx_user_object_id = models.PositiveIntegerField()
    igx_user = GenericForeignKey('igx_user_content_type', 'igx_user_object_id')

    igx_ip = models.GenericIPAddressField()
    igx_created_at = models.DateTimeField(auto_now_add=True)
    igx_end_point = models.CharField(max_length=254)
    igx_request_method = models.CharField(max_length=254)
    igx_request_body = models.TextField(blank=True, null=True)
    igx_request_meta = models.TextField(blank=True, null=True)
    igx_description = models.TextField(blank=True, null=True)

class IgxOtp(models.Model):
    email = models.EmailField()  # Store OTP associated with an email address
    otp = models.CharField(max_length=5)
    created_at = models.DateTimeField(auto_now_add=True)
    is_verified = models.BooleanField(default=False)

    def is_expired(self):
        expiration_time = self.created_at + timedelta(minutes=5)
        return timezone.now() > expiration_time

    def __str__(self):
        return f"OTP for {self.email}"

class ApiRequest(models.Model):
    user = models.ForeignKey(IgxUser, on_delete=models.CASCADE, blank=True, null=True)
    ip = models.GenericIPAddressField()
    created_at = models.DateTimeField(auto_now_add=True)
    end_point = models.CharField(max_length=240)
    request_method = models.CharField(max_length=254)
    request_body = models.TextField(blank=True, null=True)
    request_meta = models.TextField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
class AccessType(models.Model):
    access_type = models.CharField(max_length=254)
    key = models.CharField(max_length=254)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.access_type


class UnauthorizedRequestAttempt(models.Model):
    user = models.ForeignKey(IgxUser, on_delete=models.CASCADE, blank=True, null=True)
    ip = models.GenericIPAddressField()
    created_at = models.DateTimeField(auto_now_add=True)
    access = models.ForeignKey(AccessType, on_delete=models.CASCADE, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    type_choices = (
        ('api', 'API'),
        ('tabs', 'Tabs'),
        ('others', 'Others')
    )
    type = models.CharField(max_length=254, choices=type_choices)

class PasswordResetOTP(models.Model):
    user = models.ForeignKey(IgxUser, on_delete=models.CASCADE)
    otp = models.CharField(max_length=6)
    otp_id = models.CharField(max_length=64, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)
    expires_at = models.DateTimeField()

    class Meta:
        db_table = 'password_reset_otp'

class PasswordResetToken(models.Model):
    user = models.ForeignKey(IgxUser, on_delete=models.CASCADE)
    reset_token = models.CharField(max_length=64, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)
    expires_at = models.DateTimeField()

    class Meta:
        db_table = 'password_reset_token'

class CGDProgress(models.Model):
    date = models.DateField()

    ga_id = models.CharField(max_length=10)
    geographical_area = models.CharField(max_length=100)
    state_union_territory = models.CharField(max_length=100)
    authorized_entity = models.CharField(max_length=100)
    authorization_date = models.CharField(max_length=200, null=True, blank=True)

    png_total_target = models.CharField(max_length=20, null=True, blank=True)
    png_prorata_target = models.CharField(max_length=20, null=True, blank=True)
    png_achievement = models.CharField(max_length=20, null=True, blank=True)

    cng_total_target = models.FloatField(null=True, blank=True)
    cng_prorata_target = models.FloatField(null=True, blank=True)
    cng_achievement = models.IntegerField(null=True, blank=True)

    pipeline_total_target = models.FloatField(null=True, blank=True)
    pipeline_prorata_target = models.FloatField(null=True, blank=True)
    pipeline_achievement = models.FloatField(null=True, blank=True)

    def __str__(self):
        return f"{self.geographical_area} ({self.date})"

class LNGTerminal(models.Model):
    location = models.CharField(max_length=100)
    promoters = models.CharField(max_length=255)
    capacity_mmtpa = models.FloatField(null=True, blank=True)
    utilization_percent = models.FloatField(null=True, blank=True)
    period = models.CharField(max_length=20)

    def __str__(self):
        return f"{self.location} ({self.period})"



class GasPipeline(models.Model):
    nature = models.CharField(max_length=100)
    length_km = models.FloatField(null=True, blank=True)
    capacity_mmscmd = models.FloatField(null=True, blank=True)
    company = models.CharField(max_length=100)
    year = models.IntegerField()
    file_date= models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.company} ({self.year})"
from django.db import models

class MarketTrade(models.Model):
    trade_date = models.DateField()
    hub_state = models.CharField(max_length=100)
    delivery_point = models.CharField(max_length=100)
    product = models.CharField(max_length=50)
    contract = models.CharField(max_length=100)
    
    buy_bid_qty_mmbtu = models.FloatField(null=True, blank=True)
    sell_bid_qty_mmbtu = models.FloatField(null=True, blank=True)
    trade_price_inr_per_mmbtu = models.FloatField(null=True, blank=True)
    trade_qty_mmbtu = models.FloatField(null=True, blank=True)
    best_buy_bid_inr_per_mmbtu = models.FloatField(null=True, blank=True)
    best_sell_bid_inr_per_mmbtu = models.FloatField(null=True, blank=True)
    delivery_days = models.FloatField(null=True, blank=True)

    def __str__(self):
        return f"{self.contract} - {self.trade_date}"

class CBGPlantRecord(models.Model):
    type = models.CharField(max_length=255)
    metric = models.CharField(max_length=100)
    value = models.FloatField(null=True, blank=True)
    unit = models.CharField(max_length=50)
    agency = models.CharField(max_length=100)
    year = models.IntegerField()
    file_date= models.DateField(null=True, blank=True)
    foot_note = models.TextField(null=True, blank=True)

    def __str__(self):
        return f"{self.type} - {self.agency} ({self.year})"
    
class LNGUtilization(models.Model):
    location = models.CharField(max_length=100)
    promoter = models.CharField(max_length=100)
    capacity_mtpa = models.FloatField()
    month = models.CharField(max_length=10)  # e.g., "Apr`24"
    year = models.IntegerField()
    fiscal_year = models.CharField(max_length=9)  # e.g., "2024-2025"
    utilization = models.FloatField(null=True, blank=True)

    class Meta:
        unique_together = ('location', 'promoter', 'month', 'year')

    def __str__(self):
        return f"{self.location} - {self.month} {self.year}"
class CBGPlant(models.Model):
    id = models.AutoField(primary_key=True)
    plant_name = models.CharField(max_length=255)
    entity_name = models.CharField(max_length=255)
    plant_type = models.CharField(max_length=255)
    status = models.CharField(max_length=100)
    
    # Capacity fields - storing as CharField to preserve units
    gas_production_capacity = models.CharField(max_length=50)
    feedstock_capacity = models.CharField(max_length=50)
    bioslurry_production_capacity = models.CharField(max_length=50)
    fom_production_capacity = models.CharField(max_length=50)
    lfom_production_capacity = models.CharField(max_length=50)
    
    state = models.CharField(max_length=100)
    
    # Timestamp for when record was created
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'cbg_plant'
        verbose_name = 'CBG Plant'
        verbose_name_plural = 'CBG Plants'
        # ordering = ['plant_name']
    
    def __str__(self):
        return f"{self.plant_name} - {self.entity_name} ({self.state})"



#         "pidash_id":46,
        # "pidash_trade_date":"2020-12-10",
        # "pidash_delivery_date":"2021-01-28",
        # "pidash_product_name":"Monthly",
        # "pidash_contract":"MN-DH-01\/01\/21-JAN-2021",
        # "pidash_hub":"Western",
        # "pidash_state":"Gujarat",
        # "pidash_delivery_point":"Dahej",
        # "pidash_gas_category":"Normal",
        # "pidash_buy_bid_qty_mmbtu_day":500,
        # "pidash_sell_bid_qty_mmbtu_day":0,
        # "pidash_trade_price_rs":0.0,
        # "pidash_trade_price_dollar":0.0,
        # "pidash_trade_qty_day":0,
        # "pidash_schedule_qty":0,
        # "pidash_best_buy_bid_rs":475,
        # "pidash_best_sell_bid_rs":0,
        # "pidash_best_buy_bid_dollar":6.45,
        # "pidash_best_sell_bid_dollar":0.0,
        # "pidash_trade_value_inr":0.0,
        # "pidash_trade_value_usd":0.0,
        # "pidash_created_date":"2023-04-13 18:20:55",
        # "pidash_updated_date":"2023-04-13 18:20:55",
        # "pidash_st":1

class Pidash(models.Model):
    pidash_id = models.AutoField(primary_key=True)
    pidash_trade_date = models.DateField()
    pidash_delivery_date = models.DateField()
    pidash_product_name = models.CharField(max_length=100)
    pidash_contract = models.CharField(max_length=100)
    pidash_hub = models.CharField(max_length=100)
    pidash_state = models.CharField(max_length=100)
    pidash_delivery_point = models.CharField(max_length=100)
    pidash_gas_category = models.CharField(max_length=100)
    pidash_buy_bid_qty_mmbtu_day = models.FloatField()
    pidash_sell_bid_qty_mmbtu_day = models.FloatField()
    pidash_trade_price_rs = models.FloatField()
    pidash_trade_price_dollar = models.FloatField()
    pidash_trade_qty_day = models.FloatField()
    pidash_schedule_qty = models.FloatField()
    pidash_best_buy_bid_rs = models.FloatField()
    pidash_best_sell_bid_rs = models.FloatField()
    pidash_best_buy_bid_dollar = models.FloatField()
    pidash_best_sell_bid_dollar = models.FloatField()
    pidash_trade_value_inr = models.FloatField()
    pidash_trade_value_usd = models.FloatField()
    pidash_created_date = models.DateTimeField()
    pidash_updated_date = models.DateTimeField()
    pidash_st = models.IntegerField()

    def __str__(self):
        return f"{self.pidash_contract} - {self.pidash_trade_date}"