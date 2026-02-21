
import os
import django
from django.conf import settings

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecoride.settings')
django.setup()

from django.test import RequestFactory
from rides.views import dashboard
from rides.models import User, Notification

# Create a test user
try:
    user, created = User.objects.get_or_create(username='test_pilot', role='RIDER', email='test@example.com')
    if created:
        user.set_password('password')
        user.save()
        print("Created test user")
    else:
        print("Test user exists")

    # Create a notification
    Notification.objects.create(user=user, message="Test Notification", link="/")
    print("Created test notification")

    # Mock Request
    factory = RequestFactory()
    request = factory.get('/dashboard/')
    request.user = user

    # Call View
    response = dashboard(request)
    print(f"Response Code: {response.status_code}")
    
    if response.status_code == 200:
        print("Dashboard loaded successfully.")
        # Check context keys if possible? response.context_data is for TemplateResponse
        # But dashboard returns HttpResponse from render.
        # We can inspect content.
        content = response.content.decode('utf-8')
        if "COMMAND CENTER" in content:
            print("Dashboard title found.")
        if "RIDES OFFERED" in content:
            print("Rider Dashboard content found.")
        if "Test Notification" in content:
            print("Notification found.")
    else:
        print("Dashboard failed to load.")

except Exception as e:
    print(f"Error: {e}")
