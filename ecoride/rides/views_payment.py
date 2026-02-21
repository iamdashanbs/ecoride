import hashlib
import base64
import json
import logging
from django.conf import settings
from .models import Transaction, Wallet
from django.db import transaction
from django.shortcuts import redirect, get_object_or_404, render
from django.contrib import messages
from django.urls import reverse_lazy
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required

logger = logging.getLogger(__name__)

from .phonepe_utils import initiate_payment as phonepe_initiate_payment 

# Re-using the logic, but ensuring it's robust and imported correctly in views.py

@login_required # Ensure user is logged in
def initiate_payment_view(request):
    """
    View to initiate a payment to add funds to the wallet.
    """
    if request.method == 'POST':
        try:
            amount_rupees = float(request.POST.get('amount'))
            if amount_rupees <= 0:
                 messages.error(request, "Amount must be greater than 0.")
                 return redirect('add_funds') # Redirect back to form
                 
            amount_paise = int(amount_rupees * 100)
            # Use user phone or fallback
            user_phone = request.user.emergency_contact_number if request.user.emergency_contact_number else "9999999999"
            
            # Generate Unique Order ID
            import uuid
            order_id = f"TXN_{uuid.uuid4().hex[:12].upper()}"
            
            # Create Pending Transaction
            wallet, _ = Wallet.objects.get_or_create(user=request.user)
            transaction_obj = Transaction.objects.create(
                wallet=wallet,
                amount=amount_rupees,
                transaction_type='DEPOSIT',
                status='PENDING',
                order_id=order_id,
                description="Wallet Top-up via PhonePe"
            )
            
            # Construct Callback URL (pointing to our callback view)
            # IMPORTANT: For localhost, PhonePe cannot call back. 
            # In production, this must be a public URL.
            # Using current absolute URI builder.
            callback_url = request.build_absolute_uri(reverse_lazy('payment_callback'))
            
            # Initiate PhonePe Payment
            response = phonepe_initiate_payment(amount_paise, order_id, user_phone, callback_url)
            
            # Check for redirect URL in response
            # PhonePe response structure: 
            # { "success": True, "code": "PAYMENT_INITIATED", "data": { "instrumentResponse": { "redirectInfo": { "url": "..." } } } }
            if response.get('success') and response.get('data'):
                instrument_response = response['data'].get('instrumentResponse', {})
                redirect_info = instrument_response.get('redirectInfo', {})
                payment_url = redirect_info.get('url')
                
                if payment_url:
                    return redirect(payment_url)
                else:
                     logger.error(f"PhonePe Response missing redirect URL: {response}")
                     messages.error(request, "Payment Gateway Error: No redirect URL found.")
            else:
                logger.error(f"PhonePe Init Failed: {response}")
                # Message to user
                msg = response.get('message', 'Unknown Error')
                messages.error(request, f"Payment Initiation Failed: {msg}")
                
        except Exception as e:
            logger.error(f"Payment Init Exception: {e}")
            messages.error(request, f"Error: {str(e)}")
            
        return redirect('add_funds') 
        
    transactions = Transaction.objects.filter(wallet__user=request.user).order_by('-timestamp')
    return render(request, 'rides/add_funds.html', {'transactions': transactions}) 


from .phonepe_utils import check_status

@csrf_exempt
def payment_callback_view(request):
    """
    Callback handler for PhonePe Payment.
    Supports both Server-to-Server (S2S) and UI Redirect.
    """
    if request.method == 'POST':
        try:
            # PhonePe sends 'response' (base64 encoded JSON) in POST body
            encoded_response = request.POST.get('response')
            
            if not encoded_response:
                # Fallback: Sometimes frameworks parse it differently or it's in GET (unlikely for POST mode)
                print("DEBUG: Callback received POST without 'response' key.")
                logger.error("Callback received without response data")
                # Try reading raw body? No, Django handles it.
                return redirect('dashboard')
                
            # Decode Response
            decoded_response = base64.b64decode(encoded_response).decode('utf-8')
            response_data = json.loads(decoded_response)
            
            print(f"DEBUG: Payment Callback Data: {response_data}")
            logger.info(f"Payment Callback Data: {response_data}")
            
            # Extract Data
            code = response_data.get('code')
            merchant_transaction_id = response_data.get('data', {}).get('merchantTransactionId')
            
            # Find Transaction
            transaction_obj = Transaction.objects.filter(order_id=merchant_transaction_id).first()
            
            if not transaction_obj:
                print(f"DEBUG: Transaction not found: {merchant_transaction_id}")
                logger.error(f"Transaction not found for Order ID: {merchant_transaction_id}")
                messages.error(request, "Transaction not found.")
                return redirect('dashboard')

            # --- SECURITY & STATUS CHECK ---
            status_response = check_status(merchant_transaction_id)
            print(f"DEBUG: Status API Response: {status_response}")
            
            final_status = 'FAILED'
            
            if status_response and status_response.get('success') and status_response.get('code') == 'PAYMENT_SUCCESS':
                final_status = 'SUCCESS'
            elif status_response and status_response.get('code') == 'PAYMENT_PENDING':
                final_status = 'PENDING'
            else:
                # If API check failed, fallback to payload check (less secure but handles connectivity issues)
                # Only use this fallback if API call failed (returned None) BUT code is success in payload
                if status_response is None and code == 'PAYMENT_SUCCESS':
                     print("DEBUG: API Status Check Failed, trusting Payload temporarily.")
                     final_status = 'SUCCESS'
                else:
                    final_status = 'FAILED'
                
            # Update Logic
            if final_status == 'SUCCESS':
                if transaction_obj.status != 'SUCCESS':
                    with transaction.atomic():
                        transaction_obj.status = 'SUCCESS'
                        transaction_obj.save()
                        wallet = transaction_obj.wallet
                        wallet.balance += transaction_obj.amount
                        wallet.save()
                        
                        # Create Notification
                        Notification.objects.create(user=wallet.user, message=f"Wallet topped up: ₹{transaction_obj.amount}")

                    messages.success(request, f"Payment Successful! ₹{transaction_obj.amount} added to wallet.")
            elif final_status == 'PENDING':
                transaction_obj.status = 'PENDING'
                transaction_obj.save()
                messages.warning(request, "Payment is Pending. We will update your wallet once confirmed.")
            else:
                transaction_obj.status = 'FAILED'
                transaction_obj.save()
                messages.error(request, "Payment Failed or Cancelled.")
                
            return redirect('dashboard')

        except Exception as e:
            import traceback
            traceback.print_exc()
            logger.error(f"Callback Processing Error: {e}")
            messages.error(request, "Error processing payment response.")
            return redirect('dashboard')
            
    # Handle GET (User redirect or Cancel)
    # PhonePe redirect is POST, but if user cancels via Back button?
    return redirect('dashboard')
