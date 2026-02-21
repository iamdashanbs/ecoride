
import os
import django
from django.urls import reverse

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecoride.settings')
django.setup()

try:
    url = reverse('ride_chat', args=[1])
    print(f"Success: 'ride_chat' resolves to {url}")
except Exception as e:
    print(f"Error: {e}")

try:
    url = reverse('my_rides')
    print(f"Success: 'my_rides' resolves to {url}")
except Exception as e:
    print(f"Error with my_rides: {e}")
