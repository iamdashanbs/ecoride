
import os
import django
from django.conf import settings

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecoride.settings')
django.setup()

from django.test import RequestFactory
from rides.views import dashboard
from rides.models import User, Notification

# Create a test passenger
try:
    user, created = User.objects.get_or_create(username='test_passenger', role='USER', email='passenger@example.com')
    if created:
        user.set_password('password')
        user.save()
        print("Created test passenger")

    # Mock Request
    factory = RequestFactory()
    request = factory.get('/dashboard/')
    request.user = user

    # Call View
    response = dashboard(request)
    print(f"Response Code: {response.status_code}")
    
    if response.status_code == 200:
        content = response.content.decode('utf-8')
        if "RIDES TAKEN" in content:
            print("Passenger Dashboard content found.")
        else:
            print("Passenger Dashboard content MISSING.")
    else:
        print("Dashboard failed to load.")

except Exception as e:
    print(f"Error: {e}")
