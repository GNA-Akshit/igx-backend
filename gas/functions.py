from .models import ApiRequest, IgxSessionToken, UnauthorizedRequestAttempt
from functools import wraps
from rest_framework.response import Response
from rest_framework import status
from .models import IgxAccessType

APP_ACCESS_KEY = "sk_test_51J3ZQbSFSZ"
DASHBOARD = "dashboard"
def get_user_from_token(token):
    try:
        return IgxSessionToken.objects.get(igx_session_token=token).igx_user
    except IgxSessionToken.DoesNotExist:
        raise Exception('Invalid Token')
    

def api_auth(access_key=None):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            token = request.headers.get('Authorization')
            print("Token user - ",token)

            if not token:
                return Response({'message': 'Unauthorized Request', 'status': False}, status=status.HTTP_401_UNAUTHORIZED)

          
            user = get_user_from_token(token)
            end_point = request.path
    
            # Extract request method
            request_method = request.method
            
            # Extract request body (if any)
            request_body = request.body.decode('utf-8') if request.body else None
            
            # Extract request meta (optional)
            request_meta = str(request.META)  # Convert request.META to a string or format as needed

            ApiRequest.objects.create(user=user, ip=get_client_ip(request), end_point=end_point, request_method=request_method, request_body=request_body, request_meta=request_meta,)
            if user is None:
                UnauthorizedRequestAttempt.objects.create(user=None, ip=get_client_ip(request), access=IgxAccessType.objects.get(igx_key=access_key), description=request.META, type = 'api')
                return Response({'message': 'Invalid or expired session token', 'status': False}, status=status.HTTP_401_UNAUTHORIZED)

            # if access_key:
            #     user_access = user.igx_accesses.filter(igx_key=access_key, is_active=True).exists()
            #     if not user_access:
            #         UnauthorizedRequestAttempt.objects.create(user=user, ip=get_client_ip(request), access=IgxAccessType.objects.get(igx_key=access_key), description=request.META,type='api')
            #         return Response({'message': 'Access Denied', 'status': False}, status=status.HTTP_403_FORBIDDEN)

            request.user = user
            return view_func(request, *args, **kwargs)

        return _wrapped_view
    return decorator


def app_auth():
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            access_key = request.headers.get('Authorization')
            print("Access key - ",access_key)

            if not access_key:
                return Response({'message': 'Unauthorized Request', 'status': False}, status=status.HTTP_401_UNAUTHORIZED)
            if access_key != APP_ACCESS_KEY:
                return Response({'message': 'Unauthorized Request', 'status': False}, status=status.HTTP_401_UNAUTHORIZED)
            
            return view_func(request, *args, **kwargs)
        
        return _wrapped_view
    return decorator

def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip
