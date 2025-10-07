from django.urls import path
from .views import *
from .auth import *
urlpatterns = [
    path('verifyToken/', verify_token, name='verify_token'),
    path("getConsumptionData", getConsumptionData, name="getConsumptionData"),
    path("getProductionData", getProductionData, name="getProductionData"),
    path("getLNGImportData", getLNGImportData, name="getLNGImportData"),
    path("getPowerStationsData",getPowerStationsData,name="getPowerStationsData"),
    path("login/", gasLogin, name="gasLogin"),
    path("getDashboard/",getDashboardData ),
    path('requestOtp/', request_otp, name="requestOtp"),
    path('register/', register, name='register'),
    path('getMarketData', getMarketData, name='getMarketData'),
    path('getGixiData', getGixiData, name='getGixiData'),
    path('send-reset-otp/', send_reset_otp, name='send_reset_otp'),
    path('verify-reset-otp/', verify_reset_otp, name='verify_reset_otp'),
    path('reset-password/', reset_password, name='reset_password'),
    path('getCGDProgressData/', getCGDProgressData, name='getCGDProgressData'),
    path('getCBGPlantRecordData/', getCBGPlantRecordData, name='getCBGPlantRecordData'),
    path('getLNGTerminalData/', getLNGTerminalData, name='getLNGTerminalData'),
    path('getGasPipelineData/', getGasPipelineData, name='getGasPipelineData'),
    path('getMarketTradeData/', getMarketTradeData, name='getMarketTradeData'),
        path('getLNGUtilizationData/', getLNGUtilizationData, name='getLNGUtilizationData'),
    path('getCBGGobardhan/', getCBGGobardhan, name='getCBGGobardhan'),



 ]
