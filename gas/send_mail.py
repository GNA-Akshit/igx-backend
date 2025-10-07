
import random
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from email.mime.base import MIMEBase
import ssl

def generate_otp():
    # generate 5 digit otp
    return random.randint(10000, 99999)
    

