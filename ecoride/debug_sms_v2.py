import os
import django
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecoride.settings')
django.setup()

from django.conf import settings
from rides.utils import send_sms
import traceback

print("TWILIO SETTINGS (repr):")
print(f"SID: {settings.TWILIO_ACCOUNT_SID!r}")
print(f"TOKEN: {settings.TWILIO_AUTH_TOKEN!r}")
print(f"FROM: {settings.TWILIO_PHONE_NUMBER!r}")

print("\nAttempting to send SMS encoded...")
try:
    # Use a dummy number. 
    # Note: If Twilio account is trial, verify user number is needed.
    # But connection error means we didn't even reach Twilio API logic.
    success = send_sms('9999999999', 'Debug SMS')
    if success:
        print("SUCCESS")
    else:
        print("FAILED (check earlier output/logs)")
except Exception:
    traceback.print_exc()
