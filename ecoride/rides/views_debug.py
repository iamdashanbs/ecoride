from django.conf import settings
from django.http import JsonResponse
from .phonepe_utils import phonepe_client
import logging

def debug_payment_config(request):
    """
    Debug functionality to verify payment configuration.
    Only accessible to admins or in DEBUG mode.
    """
    if not request.user.is_staff and not settings.DEBUG:
         return JsonResponse({'status': 'forbidden'}, status=403)
         
    config = {
        'MERCHANT_ID': settings.PHONEPE_MERCHANT_ID,
        'SALT_KEY_LENGTH': len(settings.PHONEPE_SALT_KEY) if settings.PHONEPE_SALT_KEY else 0,
        'BASE_URL': settings.PHONEPE_BASE_URL,
        'CALLBACK_URL': settings.PHONEPE_CALLBACK_URL, # Override if exists
        'DEBUG_MODE': settings.DEBUG
    }
    
    # Try a simple status check on a fake ID to see if connectivity works
    # This usually returns 404 or success=False, but confirms we reached PhonePe
    connectivity_test = phonepe_client.check_status("TEST_CONNECTIVITY_PING")
    
    return JsonResponse({
        'config': config,
        'connectivity_response': connectivity_test
    })
