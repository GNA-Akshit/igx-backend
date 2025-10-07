from django.contrib import admin
from .models import *
# Register your models here.
@admin.register(LNGImport)
class LngImportAdmin(admin.ModelAdmin):
    list_display = ['month', 'year']
    pass

@admin.register(IgxUser)
class IgxUserAdmin(admin.ModelAdmin):
    list_display=['username']

@admin.register(State)
class StateUserAdmin(admin.ModelAdmin):
    list_display= ['state_name','state_acr']

@admin.register(ApiRequest)
class ApiRequestAdmin(admin.ModelAdmin):
    list_display = ['user', 'ip', 'created_at', 'end_point']

