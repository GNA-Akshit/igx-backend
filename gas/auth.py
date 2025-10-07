from email.mime.base import MIMEBase
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import smtplib
import ssl
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.contrib.auth import authenticate
from gas.models import IgxOtp, IgxUser
from django.core.exceptions import ObjectDoesNotExist

from django.utils import timezone

from gas.send_mail import generate_otp
import base64

EMAIL = 'no-reply@igxindia.com'
PASSWORD =  'W@613209152312uh'


def send_igx_otp_email(email, otp):
    # Ensure EMAIL and PASSWORD are defined elsewhere in your script
    # Prepare email components
    image = MIMEImage(open('static/images/IGX_logo.png', 'rb').read())
    part = MIMEBase('application', "octet-stream")
    msg = MIMEMultipart()
    msg.set_unixfrom('author')
    msg['From'] = EMAIL  # Use a valid sender email
    msg['To'] = email
    msg['Subject'] = 'Verify your email account'

    # Read and replace placeholders in the HTML template
    with open('./gas/gas_tempelate.html') as em:
        html = em.read()
        html = html.replace('{{otp}}', str(otp))
        html = html.replace('{{IGX}}', f'<img src="cid:image1">')

    # Add inline image
    image.add_header('Content-ID', '<image1>')
    msg.attach(image)

    # Attach the HTML content
    msg.attach(MIMEText(html, 'html'))

    # Send the email
    try:
        with smtplib.SMTP('smtp.office365.com', 587) as server:
            context = ssl.create_default_context()
            server.starttls(context=context)  # Upgrade connection to TLS
            server.login(EMAIL, PASSWORD)  # Login to SMTP server
            server.sendmail(EMAIL, email, msg.as_string())  # Use EMAIL as the sender
        print("Email sent successfully.")
    except Exception as e:
        print(f"Failed to send email: {e}")

def send_reset_password_email(email, otp):
    # Prepare email components
    image = MIMEImage(open('static/images/IGX_logo.png', 'rb').read())
    part = MIMEBase('application', "octet-stream")
    msg = MIMEMultipart()
    msg.set_unixfrom('author')
    msg['From'] = EMAIL  # Use a valid sender email
    msg['To'] = email
    msg['Subject'] = 'Reset your Gas Analytics password'

    # Read and replace placeholders in the HTML template
    with open('./gas/reset_password_tempelate.html') as em:
        html = em.read()
        html = html.replace('{{otp}}', str(otp))
        html = html.replace('{{IGX}}', f'<img src="cid:image1">')

    # Add inline image
    image.add_header('Content-ID', '<image1>')
    msg.attach(image)
    
    # Attach the HTML content
    msg.attach(MIMEText(html, 'html'))

    # Send the email
    try:
        with smtplib.SMTP('smtp.office365.com', 587) as server:
            context = ssl.create_default_context()
            server.starttls(context=context)  # Upgrade connection to TLS
            server.login(EMAIL, PASSWORD)  # Login to SMTP server
            server.sendmail(EMAIL, email, msg.as_string())  # Use EMAIL as the sender
        print("Email sent successfully.")
    except Exception as e:
        print(f"Failed to send email: {e}")

def decrypt_password(encrypted_password):
    key = "SIMPLE_KEY"  # Must match frontend key
    decoded_text = base64.b64decode(encrypted_password).decode()
    return ''.join(chr(ord(decoded_text[i]) ^ ord(key[i % len(key)])) for i in range(len(decoded_text)))

@api_view(['POST'])
def gasLogin(request):
    encrypted_password = request.data.get('password')
    username = request.data.get('username')

    # Decrypt the password
    password = decrypt_password(encrypted_password)

    if not password:
        return Response({"message": "Invalid credentials", "status": False})

    try:
        user = IgxUser.objects.get(username=username)
        if user.check_password(password):
            token = user.create_session_token()
            return Response({
                "message": "Login successful",
                "user": username,
                "status": True,
                "token": token.igx_session_token
            })
        else:
            return Response({"message": "Invalid credentials", "status": False})

    except IgxUser.DoesNotExist:
        return Response({"message": "Invalid credentials", "status": False})
    except Exception as e:
        print("Error:", e)
        return Response({"message": "Something went wrong. Please try again later", "status": False})
@api_view(['POST'])
def request_otp(request):
    try:
        email = request.data.get('email')
        
        # Check if email is provided
        if not email:
            return Response({"message": "Email is required", "status": False})

        # Check if a user with this email already exists
        try:
            existing_user = IgxUser.objects.get(email=email)
            return Response({"message": "User already exists", "status": False})
        except ObjectDoesNotExist:
            pass  # No user exists, continue to generate OTP

        # Check for an existing OTP that has not expired
        existing_otp = IgxOtp.objects.filter(email=email, is_verified=False).order_by('-created_at').first()
        if existing_otp and not existing_otp.is_expired():
            # If an unexpired OTP exists, send the same OTP
            send_igx_otp_email(email, existing_otp.otp)  # Placeholder for actual email-sending function
            return Response({"message": "OTP sent successfully", "status": True})

        # Generate a new OTP, save it, and send it via email
        otp_code = generate_otp()
        otp_instance = IgxOtp.objects.create(email=email, otp=otp_code, created_at=timezone.now())
        
        # Send the new OTP
        send_igx_otp_email(email, otp_code)  # Placeholder for actual email-sending function

        return Response({"message": "OTP sent successfully", "status": True})

    except Exception as e:
        print(e)
        return Response({"message": f"An error occurred: {str(e)}", "status": False})


@api_view(['POST'])
def register(request):
    # Collect data from the request
    email = request.data.get('email')
    password = request.data.get('password')
    confirm_password = request.data.get('confirm_password')
    otp = request.data.get('otp')
    full_name = request.data.get('full_name')
    company = request.data.get('company')
    designation = request.data.get('designation')
    phone = request.data.get('phone')

    password = decrypt_password(password)
    confirm_password = decrypt_password(confirm_password)
    # Check if passwords match
    if password != confirm_password:
        return Response({"message": "Passwords do not match", "status": False})
    

    # Check if email already exists (since username is the same as email)
    if IgxUser.objects.filter(email=email).exists():
        return Response({"message": "Email already exists", "status": False})
    # if IgxUser.objects.filter(phone=phone).exists():
    #     return Response({"message": "Phone number already exists", "status": False})

    # Verify OTP
    try:
        otp_instance = IgxOtp.objects.filter(email=email, otp=otp, is_verified=False).order_by('-created_at').first()
        if not otp_instance or otp_instance.is_expired():
            return Response({"message": "Invalid or expired OTP", "status": False})

        # Mark OTP as verified
        otp_instance.is_verified = True
        otp_instance.save()
    except ObjectDoesNotExist:
        return Response({"message": "Invalid OTP", "status": False})

    # Create new user
    try:
        user = IgxUser(
            email=email,
            username=email,  # Set username to be the same as email
            full_name=full_name,
            company=company,
            designation=designation,
            phone=phone,
        )
        user.set_password(password)  # Hash the password
        user.save()

        return Response({"message": "User registered successfully", "status": True})

    except Exception as e:
        print("Error during registration:", e)
        return Response({"message": "An error occurred during registration", "status": False})
