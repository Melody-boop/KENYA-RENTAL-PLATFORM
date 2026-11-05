# services.py
import base64
from datetime import datetime
import requests
from django.conf import settings


def get_mpesa_access_token():
  """Generates an OAuth access token from Safaricom Daraja API."""
  consumer_key = settings.MPESA_CONSUMER_KEY
  consumer_secret = settings.MPESA_CONSUMER_SECRET
  api_url = 'https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials'

  response = requests.get(
      api_url, auth=(consumer_key, consumer_secret), timeout=10
  )
  json_response = response.json()
  return json_response.get('access_token')


def initiate_stk_push(phone_number, amount, account_reference):
  """Triggers M-Pesa STK Push to the user's phone."""
  access_token = get_mpesa_access_token()
  endpoint = 'https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest'

  business_short_code = settings.MPESA_EXPRESS_SHORTCODE
  passkey = settings.MPESA_PASSKEY

  timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
  password_str = business_short_code + passkey + timestamp
  password = base64.b64encode(password_str.encode()).decode('utf-8')

  headers = {
      'Authorization': f'Bearer {access_token}',
      'Content-Type': 'application/json',
  }

  payload = {
      'BusinessShortCode': business_short_code,
      'Password': password,
      'Timestamp': timestamp,
      'TransactionType': 'CustomerPayBillOnline',
      'Amount': int(amount),
      'PartyA': phone_number,  # Formatted as 2547XXXXXXXX
      'PartyB': business_short_code,
      'PhoneNumber': phone_number,
      'CallBackURL': settings.MPESA_CALLBACK_URL,  # e.g., https://your-ngrok-url.ngrok-free.app/mpesa-callback/
      'AccountReference': account_reference,
      'TransactionDesc': f'Verification Fee for Listing #{account_reference}',
  }

  response = requests.post(endpoint, json=payload, headers=headers, timeout=10)
  return response.json()