import requests
try:
    print("Checking connectivity to api.twilio.com...")
    r = requests.get('https://api.twilio.com')
    print(f"Status: {r.status_code}")
except Exception as e:
    print(f"Error: {e}")
