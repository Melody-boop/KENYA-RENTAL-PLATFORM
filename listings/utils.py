import requests
import base64
from datetime import datetime
from django.conf import settings

def format_phone_number(phone_number):
    """
    Formats phone number to Daraja required format: 2547XXXXXXXX or 2541XXXXXXXX
    """
    phone = str(phone_number).strip().replace('+', '').replace(' ', '')
    if phone.startswith('0'):
        return f"254{phone[1:]}"
    elif phone.startswith('254'):
        return phone
    elif len(phone) == 9:
        return f"254{phone}"
    return phone


def get_mpesa_access_token():
    """
    Fetches an OAuth Access Token from Safaricom Daraja API.
    """
    consumer_key = getattr(settings, 'MPESA_CONSUMER_KEY', 'YOUR_CONSUMER_KEY')
    consumer_secret = getattr(settings, 'MPESA_CONSUMER_SECRET', 'YOUR_CONSUMER_SECRET')
    api_url = getattr(
        settings, 
        'MPESA_AUTH_URL', 
        'https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials'
    )
    
    try:
        response = requests.get(api_url, auth=(consumer_key, consumer_secret), timeout=10)
        response.raise_for_status()
        json_response = response.json()
        return json_response.get('access_token')
    except Exception as e:
        print(f"Error fetching M-Pesa access token: {e}")
        return None


def initiate_stk_push(phone_number, amount, account_reference="Verification Fee", transaction_desc="Listing Verification"):
    """
    Triggers an M-Pesa STK Push popup to the user's phone.
    Returns a dict with 'ResponseCode', 'CheckoutRequestID', 'MerchantRequestID', etc.
    """
    access_token = get_mpesa_access_token()
    if not access_token:
        return {"ResponseCode": "1", "CustomerMessage": "Failed to authenticate with M-Pesa server."}

    formatted_phone = format_phone_number(phone_number)
    business_short_code = getattr(settings, 'MPESA_SHORTCODE', '174379') # Default Sandbox Paybill
    passkey = getattr(settings, 'MPESA_PASSKEY', 'bfb279f9aa9bdbcf158e97dd71a467cd2e0c893059b10f78e6b72ada1ed2c919') # Default Sandbox Passkey
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    
    # Generate Password
    data_to_encode = f"{business_short_code}{passkey}{timestamp}"
    password = base64.b64encode(data_to_encode.encode()).decode('utf-8')

    stk_url = getattr(
        settings, 
        'MPESA_STK_URL', 
        'https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest'
    )
    callback_url = getattr(settings, 'MPESA_CALLBACK_URL', 'https://mydomain.com/api/mpesa/callback/')

    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }

    payload = {
        "BusinessShortCode": business_short_code,
        "Password": password,
        "Timestamp": timestamp,
        "TransactionType": "CustomerPayBillOnline",
        "Amount": int(amount),
        "PartyA": formatted_phone,
        "PartyB": business_short_code,
        "PhoneNumber": formatted_phone,
        "CallBackURL": callback_url,
        "AccountReference": account_reference[:12],
        "TransactionDesc": transaction_desc[:12]
    }

    try:
        response = requests.post(stk_url, json=payload, headers=headers, timeout=15)
        return response.json()
    except Exception as e:
        print(f"STK Push Request Failed: {e}")
        return {"ResponseCode": "1", "CustomerMessage": f"STK Push failed: {str(e)}"}