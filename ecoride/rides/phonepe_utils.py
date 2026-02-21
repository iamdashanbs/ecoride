import base64
import hashlib
import json
import logging
import requests
from django.conf import settings

logger = logging.getLogger(__name__)

class PhonePeService:
    """
    A Service Helper for PhonePe Integration
    Standard Checkout: Payload + X-VERIFY
    """

    def __init__(self):
        self.merchant_id = getattr(settings, 'PHONEPE_MERCHANT_ID', None)
        self.salt_key = getattr(settings, 'PHONEPE_SALT_KEY', None)
        self.base_url = getattr(settings, 'PHONEPE_BASE_URL', 'https://api-preprod.phonepe.com/apis/pg-sandbox')
        self.salt_index = getattr(settings, 'PHONEPE_SALT_INDEX', '1')

    def generate_checksum_post(self, base64_payload: str, endpoint: str) -> str:
        """
        Generates the X-VERIFY checksum for POST: SHA256(base64Payload + endpoint + saltKey) + ### + saltIndex
        """
        data_to_hash = f"{base64_payload}{endpoint}{self.salt_key}"
        checksum = hashlib.sha256(data_to_hash.encode('utf-8')).hexdigest()
        return f"{checksum}###{self.salt_index}"

    def generate_checksum_get(self, endpoint: str) -> str:
        """
        Generates the X-VERIFY checksum for GET: SHA256(endpoint + saltKey) + ### + saltIndex
        """
        data_to_hash = f"{endpoint}{self.salt_key}"
        checksum = hashlib.sha256(data_to_hash.encode('utf-8')).hexdigest()
        return f"{checksum}###{self.salt_index}"

    def initiate_payment(self, amount_paise: int, transaction_id: str, user_phone: str, callback_url: str):
        """
        Initiates a payment request.
        Expects amount in paise.
        """
        endpoint = "/pg/v1/pay"
        url = f"{self.base_url}{endpoint}"
        
        payload_data = {
            "merchantId": self.merchant_id,
            "merchantTransactionId": transaction_id,
            "merchantUserId": user_phone, 
            "amount": amount_paise,
            "redirectUrl": callback_url,
            "redirectMode": "POST",
            "callbackUrl": callback_url, # Server to Server callback
            "mobileNumber": user_phone,
            "paymentInstrument": {
                "type": "PAY_PAGE"
            }
        }
        
        # Base64 Encode Payload
        json_payload = json.dumps(payload_data)
        base64_payload = base64.b64encode(json_payload.encode('utf-8')).decode('utf-8')
        
        # Generate Checksum
        x_verify = self.generate_checksum_post(base64_payload, endpoint)
        
        headers = {
            "Content-Type": "application/json",
            "X-VERIFY": x_verify,
        }
        
        try:
            response = requests.post(url, json={"request": base64_payload}, headers=headers)
            # We don't raise_for_status immediately because 4xx/5xx might contain error details in JSON
            
            if response.status_code >= 400:
                logger.error(f"PhonePe Init Error: {response.text}")
                
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"PhonePe Request Exception: {e}")
            # Return mimic structure
            return {"success": False, "message": str(e)}

    def check_status(self, transaction_id: str):
        """
        Check Status API: GET /pg/v1/status/{merchantId}/{transactionId}
        """
        endpoint = f"/pg/v1/status/{self.merchant_id}/{transaction_id}"
        url = f"{self.base_url}{endpoint}"
        
        x_verify_header = self.generate_checksum_get(endpoint)
        
        headers = {
            "Content-Type": "application/json",
            "X-VERIFY": x_verify_header,
            "X-MERCHANT-ID": self.merchant_id,
        }
        
        try:
            response = requests.get(url, headers=headers)
            if response.status_code >= 400:
                logger.error(f"PhonePe Status Error: {response.text}")
                
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Status Check Exception: {e}")
            return None

# Simple export for compatibility or direct usage
phonepe_client = PhonePeService()

def initiate_payment(amount_paise, order_id, user_phone, callback_url):
    return phonepe_client.initiate_payment(amount_paise, order_id, user_phone, callback_url)
    
def check_status(order_id):
    return phonepe_client.check_status(order_id)
