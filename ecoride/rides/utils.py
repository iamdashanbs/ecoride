from django.conf import settings
from twilio.rest import Client
import logging
from django.db.models import Sum
# Remove circular imports if possible, but existing code imports models here.
# Ideally utils shouldn't import models if models import utils.
# Checking models.py: it imports timezone, uuid, etc. It does NOT import utils.
# checking views.py: imports utils.
import math

logger = logging.getLogger(__name__)

def haversine(lat1, lon1, lat2, lon2):
    """
    Calculate the great circle distance in meters between two points 
    on the earth (specified in decimal degrees)
    """
    R = 6371000  # Radius of earth in meters
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

def recalculate_ride_costs(ride):
    """
    Recalculates the cost per person based on total trip cost and number of passengers.
    Updates all APPROVED ride requests with the new price.
    refunds difference to passengers if price drops.
    """
    from .models import Wallet, Transaction # Import inside to avoid circular dependency if models imports utils elsewhere
    
    # 1. Count Total Seats (Driver + Approved Passengers)
    accepted_seats = ride.requests.filter(status__in=['APPROVED', 'IN_PROGRESS', 'COMPLETED']).aggregate(Sum('seats_needed'))['seats_needed__sum'] or 0
    
    # Avoid division by zero
    if accepted_seats > 0:
        new_price_per_person = ride.total_trip_cost / accepted_seats
    else:
        new_price_per_person = ride.total_trip_cost # Default to full cost if no one joined yet

    # Update Ride's current price
    ride.current_price_per_seat = new_price_per_person
    ride.save()

    # Bulk Update & Refund Logic
    approved_requests = ride.requests.filter(status__in=['APPROVED', 'IN_PROGRESS', 'COMPLETED'])
    
    for req in approved_requests:
        old_price = req.offered_price
        
        # Only update/refund if price changed meaningfully
        if abs(old_price - new_price_per_person) > 0.01:
            req.offered_price = new_price_per_person
            req.save()
            
            # Refund Logic
            # If (Old Price * Seats) > (New Price * Seats), Refund difference
            cost_difference = (old_price * req.seats_needed) - (new_price_per_person * req.seats_needed)
            
            if cost_difference > 0:
                # Refund to Passenger Wallet
                wallet, _ = Wallet.objects.get_or_create(user=req.passenger)
                wallet.balance += cost_difference
                wallet.save()
                
                Transaction.objects.create(
                    wallet=wallet,
                    amount=cost_difference,
                    transaction_type='REFUND'
                )
                
    # If no approved passengers, ensure current price reflects total cost (or 0 if we want to show 0?)
    if accepted_seats == 0:
        ride.current_price_per_seat = ride.total_trip_cost
        ride.save()

def send_sms(to_number, message_body):
    """
    Sends an SMS using Twilio.
    
    Args:
        to_number (str): The recipient's phone number (e.g., '+1234567890').
        message_body (str): The text content of the SMS.
        
    Returns:
        dict: {'success': bool, 'message': str, 'error': str}
    """
    if to_number and len(to_number) == 10 and not to_number.startswith('+'):
        to_number = '+91' + to_number # Assumptions: India Context based on currency

    try:
        # Check if Twilio settings are configured
        if not all([settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN, settings.TWILIO_PHONE_NUMBER]):
            msg = "Twilio settings are missing."
            logger.warning(msg)
            return {'success': False, 'message': msg}

        if "your_" in settings.TWILIO_ACCOUNT_SID: # Check for default placeholder
             msg = "Twilio credentials are default placeholders."
             logger.warning(msg)
             return {'success': False, 'message': msg}

        client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)

        message = client.messages.create(
            body=message_body,
            from_=settings.TWILIO_PHONE_NUMBER,
            to=to_number
        )
        
        logger.info(f"SMS Sent Successfully. SID: {message.sid}")
        return {'success': True, 'message': f"SMS Sent (SID: {message.sid})"}

    except Exception as e:
        error_msg = str(e)
        print(f"Twilio Technical Error: {error_msg}") # Print to console for debugging
        logger.error(f"Failed to send SMS: {error_msg}")
        return {'success': False, 'message': f"Twilio Error: {error_msg}"}
