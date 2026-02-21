from django.conf import settings
from .models import Message

def unread_messages_count(request):
    if request.user.is_authenticated:
        count = Message.objects.filter(recipient=request.user, is_read=False).count()
        return {
            'unread_count': count,
            'OPENCAGE_API_KEY': getattr(settings, 'OPENCAGE_API_KEY', '')
        }
    return {
        'unread_count': 0,
        'OPENCAGE_API_KEY': getattr(settings, 'OPENCAGE_API_KEY', '')
    }
