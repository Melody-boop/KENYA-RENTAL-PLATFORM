# listings/views.py
import base64
import json
from datetime import datetime
import requests

from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.db.models import Q
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from .forms import LandlordProfileForm, LandlordRegistrationForm, RentalHouseForm
from .models import County, MpesaTransaction, Neighborhood, RentalHouse, Town


def format_phone_number(phone):
    """Formats inputs like 0712345678, +254712345678, or 254712345678 into 254712345678"""
    cleaned = re.sub(r'\D', '', str(phone))
    if cleaned.startswith('0'):
        return '254' + cleaned[1:]
    elif cleaned.startswith('254'):
        return cleaned
    elif len(cleaned) == 9:
        return '254' + cleaned
    return cleaned


def landing_page_view(request):
    """Public landing page with 2-column landlord welcome hero."""
    return render(request, 'listings/landing.html')


def home_view(request):
    """
    Tenant property directory and advanced search filtering view.
    """
    listings = RentalHouse.objects.filter(is_verified=True)

    query = request.GET.get('q', '').strip()
    county_id = request.GET.get('county')
    town_id = request.GET.get('town')
    neighborhood_id = request.GET.get('neighborhood')
    housing_type = request.GET.get('housing_type')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')

    if query:
        listings = listings.filter(
            Q(title__icontains=query)
            | Q(description__icontains=query)
            | Q(neighborhood__name__icontains=query)
        )

    if neighborhood_id:
        listings = listings.filter(neighborhood_id=neighborhood_id)
    elif town_id:
        listings = listings.filter(town_id=town_id)
    elif county_id:
        listings = listings.filter(town__county_id=county_id)

    if housing_type:
        listings = listings.filter(housing_type=housing_type)

    if min_price:
        listings = listings.filter(monthly_rent__gte=min_price)

    if max_price:
        listings = listings.filter(monthly_rent__lte=max_price)

    counties = County.objects.prefetch_related('towns').all()
    towns = Town.objects.all()

    context = {
        'counties': counties,
        'towns': towns,
        'listings': listings.order_by('-created_at'),
        'housing_types': RentalHouse.HOUSING_TYPES,
        'selected_county': county_id,
        'selected_town': town_id,
        'selected_neighborhood': neighborhood_id,
        'selected_housing_type': housing_type,
        'selected_min_price': min_price,
        'selected_max_price': max_price,
    }
    return render(request, 'listings/home.html', context)


@login_required(login_url='login')
def create_listing_view(request):
    """Allows authenticated landlords to post a new vacant property."""
    if request.method == 'POST':
        form = RentalHouseForm(request.POST, request.FILES)
        if form.is_valid():
            listing = form.save(commit=False)
            listing.landlord = request.user
            listing.save()
            messages.success(request, 'Property created successfully!')
            return redirect('listing_detail', pk=listing.id)
    else:
        form = RentalHouseForm()

    return render(request, 'listings/create_listing.html', {'form': form})


def get_daraja_access_token():
    """Generates OAuth access token from Safaricom Daraja API."""
    consumer_key = getattr(settings, 'MPESA_CONSUMER_KEY', '')
    consumer_secret = getattr(settings, 'MPESA_CONSUMER_SECRET', '')
    api_url = (
        'https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials'
    )

    try:
        r = requests.get(
            api_url, auth=(consumer_key, consumer_secret), timeout=30
        )
        return r.json().get('access_token')
    except requests.RequestException:
        return None


def listing_detail_view(request, pk):
    """Displays property details and handles M-Pesa STK Push verification fee triggers."""
    listing = get_object_or_404(RentalHouse, pk=pk)

    if request.method == 'POST' and not listing.is_verified:
        phone_number = request.POST.get('phone_number', '')

        # Clean and format phone number
        phone_number = phone_number.strip().replace('+', '')
        if phone_number.startswith('0'):
            phone_number = '254' + phone_number[1:]
        elif not phone_number.startswith('254'):
            phone_number = '254' + phone_number

        access_token = get_daraja_access_token()
        if not access_token:
            messages.error(
                request, 'Failed to connect to M-Pesa payment gateway.'
            )
            return redirect('listing_detail', pk=listing.pk)

        stk_url = (
            'https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest'
        )
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        shortcode = getattr(settings, 'MPESA_SHORTCODE', '174379')
        passkey = getattr(
            settings,
            'MPESA_PASSKEY',
            'bfb279f9aa9bdbcf158e97dd71a467cd2e0c893059b10f78e6b72ada1ed2c919',
        )

        password_str = f'{shortcode}{passkey}{timestamp}'
        encoded_password = base64.b64encode(password_str.encode()).decode(
            'utf-8'
        )

        headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json',
        }

        payload = {
            'BusinessShortCode': shortcode,
            'Password': encoded_password,
            'Timestamp': timestamp,
            'TransactionType': 'CustomerPayBillOnline',
            'Amount': 100,
            'PartyA': phone_number,
            'PartyB': shortcode,
            'PhoneNumber': phone_number,
            'CallBackURL': getattr(
                settings,
                'MPESA_CALLBACK_URL',
                'https://mydomain.com/mpesa/callback/',
            ),
            'AccountReference': f'House_{str(listing.id)[:6]}',
            'TransactionDesc': 'Listing Verification Fee',
        }

        try:
            response = requests.post(
                stk_url, json=payload, headers=headers, timeout=10
            )
            data = response.json()

            if data.get('ResponseCode') == '0':
                checkout_id = data.get('CheckoutRequestID')
                merchant_id = data.get('MerchantRequestID')

                MpesaTransaction.objects.create(
                    listing=listing,
                    phone_number=phone_number,
                    amount=100,
                    checkout_request_id=checkout_id,
                    merchant_request_id=merchant_id,
                    status='PENDING',
                )
                messages.success(
                    request,
                    (
                        f'STK Push sent to {phone_number}. Enter your M-Pesa'
                        ' PIN to complete verification.'
                    ),
                )
            else:
                messages.error(
                    request,
                    f"M-Pesa Error: {data.get('errorMessage', 'Request failed')}",
                )
        except Exception as e:
            messages.error(request, f'STK Push error: {str(e)}')

        return redirect('listing_detail', pk=listing.pk)

    context = {'listing': listing}
    return render(request, 'listings/detail.html', context)


@csrf_exempt
def mpesa_callback(request):
    """Webhook callback endpoint for Safaricom M-Pesa payment confirmations."""
    if request.method == 'POST':
        try:
            data = json.loads(request.body.decode('utf-8'))
            stk_callback = data.get('Body', {}).get('stkCallback', {})
            checkout_id = stk_callback.get('CheckoutRequestID')
            result_code = stk_callback.get('ResultCode')

            transaction = MpesaTransaction.objects.filter(
                checkout_request_id=checkout_id
            ).first()

            if transaction:
                if result_code == 0:
                    transaction.status = 'COMPLETED'
                    items = (
                        stk_callback.get('CallbackMetadata', {})
                        .get('Item', [])
                    )
                    for item in items:
                        if item.get('Name') == 'MpesaReceiptNumber':
                            transaction.mpesa_receipt_number = item.get(
                                'Value'
                            )
                    transaction.save()

                    # Verify and publish listing
                    listing = transaction.listing
                    listing.is_verified = True
                    listing.save()
                else:
                    transaction.status = 'FAILED'
                    transaction.save()

            return JsonResponse({'ResultCode': 0, 'ResultDesc': 'Success'})
        except Exception as e:
            return JsonResponse({'ResultCode': 1, 'ResultDesc': str(e)})

    return JsonResponse(
        {'ResultCode': 1, 'ResultDesc': 'Invalid Request Method'}
    )


def load_towns(request):
    """AJAX endpoint to load towns dynamically for a given county."""
    county_id = request.GET.get('county_id')
    towns = Town.objects.filter(county_id=county_id).order_by('name')
    return JsonResponse(list(towns.values('id', 'name')), safe=False)


def load_neighborhoods(request):
    """AJAX endpoint to load neighborhoods dynamically for a given town."""
    town_id = request.GET.get('town_id')
    neighborhoods = Neighborhood.objects.filter(town_id=town_id).order_by('name')
    return JsonResponse(list(neighborhoods.values('id', 'name')), safe=False)


def register_view(request):
    """Landlord registration view."""
    if request.user.is_authenticated:
        return redirect('landlord_dashboard')

    if request.method == 'POST':
        form = LandlordRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            # If your user model uses full_name or username, assign it here:
            if hasattr(user, 'username'):
                user.username = form.cleaned_data['full_name']
            user.set_password(form.cleaned_data['password'])
            user.save()
            
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('landlord_dashboard')
    else:
        form = LandlordRegistrationForm()
    return render(request, 'listings/register.html', {'form': form})

def login_view(request):
    """Landlord login view."""
    if request.user.is_authenticated:
        return redirect('landlord_dashboard')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, 'Welcome back!')
            return redirect('landlord_dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()
    return render(request, 'listings/login.html', {'form': form})


def logout_view(request):
    """Logs out the active user."""
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')


@login_required(login_url='login')
def landlord_dashboard(request):
    """Displays landlord dashboard with managed listings and summary metrics."""
    user_properties = RentalHouse.objects.filter(
        landlord=request.user
    ).order_by('-created_at')

    verified_count = user_properties.filter(is_verified=True).count()
    pending_count = user_properties.filter(is_verified=False).count()

    context = {
        'properties': user_properties,
        'listings': user_properties,
        'verified_count': verified_count,
        'pending_count': pending_count,
    }
    return render(request, 'listings/dashboard.html', context)


@login_required(login_url='login')
def profile_edit_view(request):
    """Allows landlords to update their contact and profile details."""
    if request.method == 'POST':
        form = LandlordProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('landlord_dashboard')
    else:
        form = LandlordProfileForm(instance=request.user)

    return render(request, 'listings/profile_edit.html', {'form': form})
# In listings/views.py
from django.shortcuts import render

def terms_of_service_view(request):
    """Renders the Terms of Service document."""
    return render(request, 'listings/terms.html')

def privacy_policy_view(request):
    """Renders the Privacy Policy document."""
    return render(request, 'listings/privacy.html')