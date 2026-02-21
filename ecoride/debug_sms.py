import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecoride.settings')
django.setup()

from rides.utils import send_sms
from django.conf import settings

print("TWILIO SETTINGS:")
print(f"SID: {settings.TWILIO_ACCOUNT_SID}")
print(f"TOKEN: {settings.TWILIO_AUTH_TOKEN}")
print(f"FROM: {settings.TWILIO_PHONE_NUMBER}")

# Try to send SMS
print("\nAttempting to send SMS...")
success = send_sms('9999999999', 'Test SMS from EcoRide Debugger')

if success:
    print("SMS Sent Successfully!")
else:
    print("SMS Failed!")
