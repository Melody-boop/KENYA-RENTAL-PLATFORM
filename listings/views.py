from .models import PasswordResetCode
import base64
import json
import logging
import re
from datetime import timedelta
from decimal import Decimal, InvalidOperation
import requests

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, get_user_model, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from .forms import (
    LandlordPasswordChangeForm,
    LandlordProfileForm,
    LandlordRegistrationForm,
    RentalHouseForm,
    TenantRegistrationForm,
)
from .models import County, MpesaTransaction, Neighborhood, RentalHouse, RentalHousePhoto, Town

logger = logging.getLogger(__name__)

LISTING_VERIFICATION_FEE = 100
PENDING_TIMEOUT_SECONDS = 90


def expire_stale_pending_payments(house):
    """Marks pending STK transactions older than 90 seconds as timed out."""
    cutoff = timezone.now() - timedelta(seconds=PENDING_TIMEOUT_SECONDS)
    MpesaTransaction.objects.filter(
        listing=house,
        status='pending',
        checkout_request_id__isnull=False,
        created_at__lt=cutoff,
    ).update(
        status='timeout',
        result_desc='Payment prompt expired after 90 seconds. Initiate payment again or paste M-Pesa SMS.',
    )


def format_phone_number(phone):
    """Formats inputs like 0712345678, +254712345678, or 254712345678 into 254712345678."""
    cleaned = re.sub(r'\D', '', str(phone))
    if cleaned.startswith('0'):
        return '254' + cleaned[1:]
    if cleaned.startswith('254'):
        return cleaned
    if len(cleaned) == 9:
        return '254' + cleaned
    return cleaned


def landing_page_view(request):
    """Public landing page with featured available properties."""
    featured_listings = RentalHouse.objects.filter(
        status='ACTIVE'
    ).order_by('-created_at')[:6]

    return render(request, 'listings/landing.html', {
        'featured_listings': featured_listings
    })

def terms_of_service_view(request):
    """Displays the platform terms of service."""
    return render(request, 'listings/terms_of_service.html')


def privacy_policy_view(request):
    """Displays the platform privacy policy."""
    return render(request, 'listings/privacy_policy.html')


def home_view(request):
    """Tenant property directory and advanced search filtering view."""
    listings = RentalHouse.objects.filter(
    status='ACTIVE'
)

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

    counties = County.objects.prefetch_related('towns').all().order_by('name')
    towns = Town.objects.all().order_by('name')

    context = {
        'counties': counties,
        'towns': towns,
        'houses': listings.order_by('-created_at'),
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
@user_passes_test(lambda user: user.is_landlord, login_url='login')
def create_listing_view(request):
    """Allows authenticated landlords to post a new vacant property."""
    if request.method == 'POST':
        form = RentalHouseForm(request.POST, request.FILES)
        if form.is_valid():
            listing = form.save(commit=False)
            listing.landlord = request.user
            uploaded_photos = form.cleaned_data.get('photos', [])
            if not listing.image and uploaded_photos:
                listing.image = uploaded_photos.pop(0)
            listing.save()
            RentalHousePhoto.objects.bulk_create([
                RentalHousePhoto(listing=listing, image=photo)
                for photo in uploaded_photos
            ])
            messages.success(request, 'Property saved. Review the listing fee and start publication when ready.')
            return redirect('listing_payment', pk=listing.id)
    else:
        form = RentalHouseForm()

    counties = County.objects.all().order_by('name')
    return render(request, 'listings/create_listing.html', {
        'form': form,
        'counties': counties,
    })


@login_required(login_url='login')
@user_passes_test(lambda user: user.is_landlord, login_url='login')
def edit_listing_view(request, pk):
    listing = get_object_or_404(RentalHouse, pk=pk, landlord=request.user)
    if request.method == 'POST':
        form = RentalHouseForm(request.POST, request.FILES, instance=listing)
        if form.is_valid():
            updated_listing = form.save(commit=False)
            uploaded_photos = form.cleaned_data.get('photos', [])
            if not updated_listing.image and uploaded_photos:
                updated_listing.image = uploaded_photos.pop(0)
            updated_listing.save()
            RentalHousePhoto.objects.bulk_create([
                RentalHousePhoto(listing=updated_listing, image=photo)
                for photo in uploaded_photos
            ])
            messages.success(request, 'Property details updated.')
            return redirect('landlord_dashboard')
    else:
        form = RentalHouseForm(instance=listing)
        if listing.town_id and listing.town.county_id:
            form.initial['county'] = listing.town.county_id

    return render(request, 'listings/edit_listing.html', {
        'form': form,
        'listing': listing,
        'counties': County.objects.all().order_by('name'),
    })


def get_mpesa_configuration_error():
    """Return a safe configuration message without revealing credential values."""
    environment = getattr(settings, 'MPESA_ENVIRONMENT', '').lower()
    if environment not in {'sandbox', 'production'}:
        return 'M-Pesa environment must be set to sandbox or production.'

    missing = [
        setting_name
        for setting_name in (
            'MPESA_CONSUMER_KEY',
            'MPESA_CONSUMER_SECRET',
            'MPESA_PASSKEY',
            'MPESA_SHORTCODE',
        )
        if not str(getattr(settings, setting_name, '')).strip()
    ]
    if missing:
        return (
            'M-Pesa is not configured. Set these environment variables for the selected Daraja environment: '
            + ', '.join(missing)
        )

    callback_url = getattr(settings, 'MPESA_CALLBACK_URL', '')
    if not callback_url.startswith('https://') or not callback_url.rstrip('/').endswith('/mpesa/callback'):
        return 'Set MPESA_CALLBACK_URL to a public HTTPS URL ending in /mpesa/callback/.'
    return None


def get_daraja_access_token():
    """Generate a Daraja OAuth token without logging or exposing credentials."""
    configuration_error = get_mpesa_configuration_error()
    if configuration_error:
        logger.error('Daraja token request skipped: %s', configuration_error)
        return None

    consumer_key = getattr(settings, 'MPESA_CONSUMER_KEY', '')
    consumer_secret = getattr(settings, 'MPESA_CONSUMER_SECRET', '')
    environment = getattr(settings, 'MPESA_ENVIRONMENT', 'sandbox').lower()
    host = 'api.safaricom.co.ke' if environment == 'production' else 'sandbox.safaricom.co.ke'
    api_url = f'https://{host}/oauth/v1/generate?grant_type=client_credentials'

    try:
        response = requests.get(api_url, auth=(consumer_key, consumer_secret), timeout=30)
        response.raise_for_status()
        access_token = response.json().get('access_token')
        if not access_token:
            logger.error('Daraja token response did not contain an access token.')
        return access_token
    except requests.HTTPError as error:
        status_code = error.response.status_code if error.response is not None else 'unknown'
        logger.error('Daraja OAuth request failed with HTTP status %s.', status_code)
    except requests.RequestException as error:
        logger.error('Daraja OAuth network request failed: %s.', error.__class__.__name__)
    except ValueError:
        logger.error('Daraja OAuth returned invalid JSON.')
    return None


@login_required(login_url='login')
@user_passes_test(lambda user: user.is_landlord, login_url='login')
def listing_payment_view(request, pk):
    house = get_object_or_404(RentalHouse, pk=pk, landlord=request.user)
    expire_stale_pending_payments(house)
    latest_payment = house.transactions.exclude(
        checkout_request_id__isnull=True
    ).order_by('-created_at').first()
    return render(request, 'listings/listing_payment.html', {
        'house': house,
        'listing': house,
        'listing_fee': LISTING_VERIFICATION_FEE,
        'latest_payment': latest_payment,
        'payment_history': house.transactions.order_by('-created_at'),
    })


@login_required(login_url='login')
@user_passes_test(lambda user: user.is_landlord, login_url='login')
def payment_status(request, pk):
    """Displays payment status and history for a landlord's listing."""
    house = get_object_or_404(RentalHouse, pk=pk, landlord=request.user)
    expire_stale_pending_payments(house)
    latest_payment = house.transactions.order_by('-created_at').first()
    return render(request, 'listings/listing_payment.html', {
        'house': house,
        'listing': house,
        'listing_fee': LISTING_VERIFICATION_FEE,
        'latest_payment': latest_payment,
        'payment_history': house.transactions.order_by('-created_at'),
    })


def listing_detail_view(request, pk):
    """Displays property details and handles M-Pesa STK Push verification fee triggers."""
    house = get_object_or_404(RentalHouse, pk=pk)
    is_owner = request.user.is_authenticated and house.landlord == request.user
    if house.status == 'OCCUPIED' and not is_owner:
        messages.info(request, 'This property is no longer available.')
        return redirect('home')

    if request.method == 'POST' and is_owner and not house.is_verified:
        raw_phone = request.POST.get('phone_number', '')
        phone_number = format_phone_number(raw_phone)
        if not re.fullmatch(r'254[17]\d{8}', phone_number):
            messages.error(request, 'Enter a valid Kenyan M-Pesa phone number, such as 254712345678.')
            return redirect('listing_payment', pk=house.pk)

        configuration_error = get_mpesa_configuration_error()
        if configuration_error:
            messages.error(request, configuration_error)
            return redirect('listing_payment', pk=house.pk)

        with transaction.atomic():
            locked_house = RentalHouse.objects.select_for_update().get(pk=house.pk)
            if locked_house.is_verified:
                messages.info(request, 'This listing is already verified and published.')
                return redirect('listing_payment', pk=locked_house.pk)

            expire_stale_pending_payments(locked_house)

            active_pending = MpesaTransaction.objects.filter(
                listing=locked_house,
                status='pending',
                checkout_request_id__isnull=False,
            ).first()
            if active_pending:
                messages.info(
                    request,
                    'An M-Pesa prompt is already active for this property. Complete it within 90 seconds or cancel it to retry.',
                )
                return redirect('listing_payment', pk=locked_house.pk)

        access_token = get_daraja_access_token()
        if not access_token:
            messages.error(
                request,
                'Could not authenticate with M-Pesa. Check that the selected Daraja environment matches your consumer credentials and shortcode.',
            )
            return redirect('listing_payment', pk=house.pk)

        environment = getattr(settings, 'MPESA_ENVIRONMENT', 'sandbox').lower()
        host = 'api.safaricom.co.ke' if environment == 'production' else 'sandbox.safaricom.co.ke'
        stk_url = f'https://{host}/mpesa/stkpush/v1/processrequest'
        timestamp = timezone.localtime(timezone.now()).strftime('%Y%m%d%H%M%S')
        shortcode = str(getattr(settings, 'MPESA_SHORTCODE', '')).strip()
        passkey = str(getattr(settings, 'MPESA_PASSKEY', '')).strip()
        callback_url = str(getattr(settings, 'MPESA_CALLBACK_URL', '')).strip()

        password_str = f'{shortcode}{passkey}{timestamp}'
        encoded_password = base64.b64encode(password_str.encode('utf-8')).decode('utf-8')

        headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json',
        }

        payload = {
            'BusinessShortCode': shortcode,
            'Password': encoded_password,
            'Timestamp': timestamp,
            'TransactionType': 'CustomerPayBillOnline',
            'Amount': LISTING_VERIFICATION_FEE,
            'PartyA': phone_number,
            'PartyB': shortcode,
            'PhoneNumber': phone_number,
            'CallBackURL': callback_url,
            'AccountReference': f'House_{str(house.id)[:6]}',
            'TransactionDesc': 'Listing Verification Fee',
        }

        try:
            response = requests.post(stk_url, json=payload, headers=headers, timeout=15)
            response.raise_for_status()
            data = response.json()

            if str(data.get('ResponseCode')) == '0':
                checkout_id = data.get('CheckoutRequestID')
                merchant_id = data.get('MerchantRequestID')
                if not checkout_id:
                    messages.error(request, 'M-Pesa did not return a checkout reference. Please try again.')
                    return redirect('listing_payment', pk=house.pk)

                with transaction.atomic():
                    locked_house = RentalHouse.objects.select_for_update().get(pk=house.pk)
                    if locked_house.is_verified:
                        return redirect('listing_payment', pk=locked_house.pk)
                    MpesaTransaction.objects.create(
                        listing=locked_house,
                        phone_number=phone_number,
                        amount=LISTING_VERIFICATION_FEE,
                        checkout_request_id=checkout_id,
                        merchant_request_id=merchant_id,
                        status='pending',
                        result_desc=data.get('ResponseDescription', 'STK prompt sent; enter PIN within 90 seconds.'),
                    )

                messages.success(
                    request,
                    f'STK Push sent to {phone_number}. Enter your M-Pesa PIN within 90 seconds to complete verification.',
                )
            else:
                messages.error(
                    request,
                    f"M-Pesa Error: {data.get('errorMessage') or data.get('ResponseDescription') or 'Request failed'}",
                )
        except requests.HTTPError as error:
            response_data = {}
            if error.response is not None:
                try:
                    response_data = error.response.json()
                except ValueError:
                    pass
            safe_message = (
                response_data.get('errorMessage')
                or response_data.get('ResponseDescription')
                or 'M-Pesa rejected the request. Confirm the sandbox/production shortcode and passkey match.'
            )
            logger.error(
                'Daraja STK request was rejected with HTTP status %s.',
                error.response.status_code if error.response else 'unknown',
            )
            messages.error(request, f'M-Pesa could not start the payment: {safe_message}')
        except requests.RequestException as error:
            logger.error('Daraja STK network request failed: %s.', error.__class__.__name__)
            messages.error(request, 'Could not reach M-Pesa. Check the server network connection and try again.')
        except (ValueError, IntegrityError):
            logger.exception('Could not process Daraja STK response or save its transaction.')
            messages.error(request, 'M-Pesa returned an invalid response. Please retry or check payment history.')

        return redirect('listing_payment', pk=house.pk)

    context = {
        'house': house,
        'listing': house,
        'is_owner': is_owner,
        'latest_payment': (
            house.transactions.exclude(checkout_request_id__isnull=True)
            .order_by('-created_at')
            .first()
            if is_owner and not house.is_verified
            else None
        ),
    }
    return render(request, 'listings/listing_detail.html', context)


@login_required(login_url='login')
@user_passes_test(lambda user: user.is_landlord, login_url='login')
@require_POST
def cancel_mpesa_payment(request, pk, checkout_request_id):
    """Allows a landlord to cancel a pending M-Pesa prompt without approving the listing."""
    house = get_object_or_404(RentalHouse, pk=pk, landlord=request.user)
    if house.is_verified:
        messages.info(request, 'This listing is already verified and published.')
        return redirect('listing_payment', pk=house.pk)

    with transaction.atomic():
        payment = (
            MpesaTransaction.objects.select_for_update()
            .filter(
                listing=house,
                checkout_request_id=checkout_request_id,
                status='pending',
            )
            .first()
        )
        if not payment:
            messages.info(request, 'This payment request is no longer pending.')
            return redirect('listing_payment', pk=house.pk)

        payment.status = 'cancelled'
        payment.result_desc = 'Cancelled by landlord.'
        payment.save(update_fields=['status', 'result_desc'])

    messages.info(
        request,
        'Pending M-Pesa request cancelled. You can initiate payment again or paste your M-Pesa SMS.',
    )
    return redirect('listing_payment', pk=house.pk)


@login_required(login_url='login')
@user_passes_test(lambda user: user.is_landlord, login_url='login')
@require_POST
def update_listing_status(request, pk):
    house = get_object_or_404(RentalHouse, pk=pk, landlord=request.user)
    if not house.is_verified:
        messages.error(request, 'Verify this listing before changing its availability.')
        return redirect('listing_detail', pk=house.pk)

    new_status = request.POST.get('status')
    if new_status not in {'ACTIVE', 'OCCUPIED'}:
        messages.error(request, 'Choose a valid property availability status.')
        return redirect('listing_detail', pk=house.pk)

    house.status = new_status
    house.save(update_fields=['status', 'updated_at'])
    if new_status == 'OCCUPIED':
        messages.success(request, 'Property marked as taken and removed from public search.')
    else:
        messages.success(request, 'Property marked as available and visible in public search.')
    return redirect('landlord_dashboard')


@login_required(login_url='login')
@user_passes_test(lambda user: user.is_landlord, login_url='login')
@require_POST
def delete_listing(request, pk):
    house = get_object_or_404(RentalHouse, pk=pk, landlord=request.user)
    title = house.title
    photo_files = [p.image for p in house.photos.all() if p.image]
    main_image = house.image if house.image else None
    house_video = house.video if house.video else None

    house.delete()

    for f in photo_files:
        f.delete(save=False)
    if main_image:
        main_image.delete(save=False)
    if house_video:
        house_video.delete(save=False)

    messages.success(request, f'"{title}" was deleted and removed from public listings.')
    return redirect('landlord_dashboard')


@csrf_exempt
@require_POST
def mpesa_callback(request):
    """Webhook callback endpoint for Safaricom M-Pesa payment confirmations."""
    try:
        data = json.loads(request.body.decode('utf-8'))
        stk_callback = data.get('Body', {}).get('stkCallback', {})
        checkout_id = stk_callback.get('CheckoutRequestID')
        if not checkout_id or stk_callback.get('ResultCode') is None:
            raise ValueError('Missing CheckoutRequestID or ResultCode')
        result_code = int(stk_callback.get('ResultCode'))
    except (ValueError, TypeError, AttributeError, UnicodeDecodeError):
        return JsonResponse({'ResultCode': 1, 'ResultDesc': 'Invalid callback payload'}, status=400)

    with transaction.atomic():
        payment = MpesaTransaction.objects.select_for_update().filter(
            checkout_request_id=checkout_id
        ).first()
        if not payment:
            return JsonResponse({'ResultCode': 0, 'ResultDesc': 'No matching transaction'})
        if payment.status in {'completed', 'cancelled', 'timeout', 'failed'}:
            return JsonResponse({'ResultCode': 0, 'ResultDesc': 'Already finalized'})

        result_desc = stk_callback.get('ResultDesc', '')
        if result_code == 0:
            metadata = stk_callback.get('CallbackMetadata', {}).get('Item', [])
            receipt = next(
                (item.get('Value') for item in metadata if item.get('Name') == 'MpesaReceiptNumber'),
                None,
            )
            raw_amount = next(
                (item.get('Value') for item in metadata if item.get('Name') == 'Amount'),
                None,
            )
            try:
                paid_amount = Decimal(str(raw_amount)) if raw_amount is not None else None
            except InvalidOperation:
                paid_amount = None

            expected_amount = Decimal(str(payment.amount))
            if not receipt or paid_amount is None or paid_amount != expected_amount:
                payment.status = 'failed'
                payment.mpesa_receipt_number = receipt
                payment.result_desc = (
                    f'Callback amount ({raw_amount}) did not meet required listing fee ({expected_amount}).'
                )
                payment.save(update_fields=['status', 'mpesa_receipt_number', 'result_desc'])
            else:
                payment.status = 'completed'
                payment.mpesa_receipt_number = receipt
                payment.result_desc = result_desc or 'Payment completed.'
                payment.save(update_fields=['status', 'mpesa_receipt_number', 'result_desc'])
                RentalHouse.objects.filter(pk=payment.listing_id).update(
                    is_verified=True,
                    is_published=True,
                    status='ACTIVE',
                )
        elif result_code == 1032:
            payment.status = 'cancelled'
            payment.result_desc = 'Cancelled by customer on M-Pesa prompt.'
            payment.save(update_fields=['status', 'result_desc'])
        elif result_code in (1037, 1019):
            payment.status = 'timeout'
            payment.result_desc = 'Prompt timed out. Initiate payment again or paste M-Pesa SMS.'
            payment.save(update_fields=['status', 'result_desc'])
        else:
            payment.status = 'failed'
            payment.result_desc = result_desc or f'M-Pesa request failed with result code {result_code}.'
            payment.save(update_fields=['status', 'result_desc'])

    return JsonResponse({'ResultCode': 0, 'ResultDesc': 'Success'})


@login_required(login_url='login')
@require_GET
def check_mpesa_status(request, pk, checkout_request_id):
    with transaction.atomic():
        payment = get_object_or_404(
            MpesaTransaction.objects.select_related('listing').select_for_update(),
            listing_id=pk,
            checkout_request_id=checkout_request_id,
            listing__landlord=request.user,
        )
        cutoff = timezone.now() - timedelta(seconds=PENDING_TIMEOUT_SECONDS)
        if payment.status == 'pending' and payment.created_at < cutoff:
            payment.status = 'timeout'
            payment.result_desc = (
                'Payment prompt expired after 90 seconds. Initiate payment again or paste M-Pesa SMS.'
            )
            payment.save(update_fields=['status', 'result_desc'])

    return JsonResponse({
        'status': payment.status,
        'result_desc': payment.result_desc,
        'mpesa_receipt_number': payment.mpesa_receipt_number,
        'listing_verified': payment.listing.is_verified,
        'is_cancelled': payment.status == 'cancelled',
        'needs_retry_or_sms': payment.status in {'failed', 'timeout', 'cancelled'},
    })


@login_required(login_url='login')
@require_POST
def verify_manual_mpesa(request, pk):
    house = get_object_or_404(RentalHouse, pk=pk, landlord=request.user)
    if house.is_verified:
        messages.info(request, 'This listing is already verified.')
        return redirect('listing_detail', pk=house.pk)

    sms_text = request.POST.get('sms_message', '').strip()
    receipt_match = re.search(r'(?<![A-Z0-9])([A-Z0-9]{10})(?![A-Z0-9])', sms_text.upper())
    amount_match = re.search(r'\b(?:KSH|KES)\s*([\d,]+(?:\.\d{1,2})?)', sms_text, re.IGNORECASE)
    if not receipt_match or not amount_match:
        messages.error(request, 'We could not find a 10-character receipt code and KSh amount in that SMS.')
        return redirect('verify_manual_mpesa_page', pk=house.pk)

    receipt = receipt_match.group(1)
    try:
        amount = Decimal(amount_match.group(1).replace(',', ''))
    except InvalidOperation:
        messages.error(request, 'The amount in that SMS is not valid.')
        return redirect('verify_manual_mpesa_page', pk=house.pk)
    if amount < Decimal('100'):
        messages.error(request, 'The M-Pesa payment must be at least KSh 100.')
        return redirect('verify_manual_mpesa_page', pk=house.pk)
    if MpesaTransaction.objects.filter(mpesa_receipt_number=receipt).exists():
        messages.error(request, 'That M-Pesa receipt code has already been submitted.')
        return redirect('verify_manual_mpesa_page', pk=house.pk)

    try:
        MpesaTransaction.objects.create(
            listing=house,
            phone_number=format_phone_number(request.user.phone_number),
            amount=amount,
            mpesa_receipt_number=receipt,
            status='pending',
            result_desc='Manual SMS submitted; awaiting receipt verification by an administrator.',
            verification_method='manual',
        )
    except IntegrityError:
        messages.error(request, 'That M-Pesa receipt code has already been submitted.')
        return redirect('verify_manual_mpesa_page', pk=house.pk)

    messages.success(request, 'SMS received. Your receipt is awaiting verification; your listing will be published once confirmed.')
    return redirect('listing_detail', pk=house.pk)


@login_required(login_url='login')
def verify_manual_mpesa_page(request, pk):
    house = get_object_or_404(RentalHouse, pk=pk, landlord=request.user)
    return render(request, 'listings/verify_manual.html', {'house': house})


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
        return redirect('landlord_dashboard' if request.user.is_landlord else 'home')

    if request.method == 'POST':
        form = LandlordRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            if hasattr(user, 'username'):
                user.username = form.cleaned_data['full_name']
            name_parts = form.cleaned_data['full_name'].strip().split(maxsplit=1)
            user.first_name = name_parts[0]
            user.last_name = name_parts[1] if len(name_parts) > 1 else ''
            user.email = form.cleaned_data['email'].strip().lower()
            user.is_landlord = True
            user.is_tenant = False
            user.set_password(form.cleaned_data['password'])
            user.save()

            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, 'Account created successfully!')
            return redirect('landlord_dashboard')
    else:
        form = LandlordRegistrationForm()
    return render(request, 'listings/register.html', {'form': form})


def login_view(request):
    """Landlord login view."""
    if request.user.is_authenticated:
        return redirect('landlord_dashboard' if request.user.is_landlord else 'home')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, 'Welcome back!')
            return redirect('landlord_dashboard')
        messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()
    return render(request, 'listings/login.html', {'form': form})


def tenant_login_view(request):
    """Authenticate a tenant with email and password only."""
    if request.user.is_authenticated:
        return redirect('landlord_dashboard' if request.user.is_landlord else 'home')

    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')
        user = authenticate(request, email=email, password=password)
        if user and not user.is_landlord:
            login(request, user)
            messages.success(request, 'Welcome back. You can now contact landlords.')
            next_url = request.POST.get('next') or request.GET.get('next')
            if next_url and url_has_allowed_host_and_scheme(next_url, {request.get_host()}, require_https=request.is_secure()):
                return redirect(next_url)
            return redirect('home')
        messages.error(request, 'The email or password is incorrect.')

    return render(request, 'listings/tenant_login.html')


def tenant_register_view(request):
    """Create a tenant account using only email and password."""
    if request.user.is_authenticated:
        return redirect('landlord_dashboard' if request.user.is_landlord else 'home')

    form = TenantRegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        email = form.cleaned_data['email']
        password = form.cleaned_data['password']
        try:
            validate_password(password)
        except ValidationError as error:
            form.add_error('password', error)
        else:
            user_model = get_user_model()
            try:
                user = user_model.objects.create_user(
                    email=email,
                    password=password,
                    is_tenant=True,
                    is_landlord=False,
                )
            except IntegrityError:
                form.add_error('email', 'An account already exists for this email.')
            else:
                login(request, user, backend='listings.auth_backends.EmailBackend')
                messages.success(request, 'Your tenant account is ready. You can now enquire about properties.')
                next_url = request.POST.get('next') or request.GET.get('next')
                if next_url and url_has_allowed_host_and_scheme(next_url, {request.get_host()}, require_https=request.is_secure()):
                    return redirect(next_url)
                return redirect('home')

    return render(request, 'listings/tenant_register.html', {'form': form})


def logout_view(request):
    """Logs out the active user."""
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')


@login_required(login_url='login')
@user_passes_test(lambda user: user.is_landlord, login_url='login')
def landlord_dashboard(request):
    """Displays landlord dashboard with managed listings and summary metrics."""
    user_properties = RentalHouse.objects.filter(landlord=request.user)

    published_count = user_properties.filter(is_verified=True, status='ACTIVE').count()
    unpublished_count = user_properties.filter(is_verified=False).count()
    unavailable_count = user_properties.filter(status='OCCUPIED').count()
    total_count = user_properties.count()
    payment_history = MpesaTransaction.objects.filter(
        listing__landlord=request.user,
    ).select_related('listing').order_by('-created_at')

    search_query = request.GET.get('q', '').strip()
    property_type = request.GET.get('type', '')
    publication_status = request.GET.get('publication', '')
    availability = request.GET.get('availability', '')
    sort_order = 'oldest' if request.GET.get('sort') == 'oldest' else 'newest'

    properties = user_properties.select_related(
        'town', 'town__county', 'neighborhood', 'landmark'
    )
    if search_query:
        properties = properties.filter(
            Q(title__icontains=search_query)
            | Q(neighborhood__name__icontains=search_query)
            | Q(town__name__icontains=search_query)
            | Q(town__county__name__icontains=search_query)
        )
    if property_type in dict(RentalHouse.HOUSING_TYPES):
        properties = properties.filter(housing_type=property_type)
    if publication_status == 'published':
        properties = properties.filter(is_verified=True)
    elif publication_status == 'unpublished':
        properties = properties.filter(is_verified=False)
    if availability == 'available':
        properties = properties.filter(is_verified=True, status='ACTIVE')
    elif availability == 'unavailable':
        properties = properties.filter(status='OCCUPIED')

    properties = properties.order_by('created_at' if sort_order == 'oldest' else '-created_at')
    paginator = Paginator(properties, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        'properties': page_obj,
        'page_obj': page_obj,
        'paginator': paginator,
        'property_types': RentalHouse.HOUSING_TYPES,
        'search_query': search_query,
        'selected_type': property_type,
        'selected_publication': publication_status,
        'selected_availability': availability,
        'selected_sort': sort_order,
        'total_count': total_count,
        'published_count': published_count,
        'unpublished_count': unpublished_count,
        'unavailable_count': unavailable_count,
        'payment_history': payment_history,
    }
    return render(request, 'listings/dashboard.html', context)


@login_required(login_url='login')
@user_passes_test(lambda user: user.is_landlord, login_url='login')
def profile_edit_view(request):
    """Allows a landlord to update their profile details and password."""
    profile_form = LandlordProfileForm(request.POST or None, instance=request.user)
    password_form = LandlordPasswordChangeForm(request.user, request.POST or None)

    if request.method == 'POST':
        form_type = request.POST.get('form_type', 'profile')
        if form_type == 'password':
            if password_form.is_valid():
                user = password_form.save()
                update_session_auth_hash(request, user)
                messages.success(request, 'Your password has been updated.')
                return redirect('profile_edit')
        elif profile_form.is_valid():
            profile_form.save()
            messages.success(request, 'Your profile details have been saved.')
            return redirect('profile_edit')

    return render(request, 'listings/profile_edit.html', {
        'form': profile_form,
        'profile_form': profile_form,
        'password_form': password_form,
    })


import random as _reset_random
import secrets as _reset_secrets
from django.core.mail import send_mail as _reset_send_mail
from django.db.models import Q as _ResetQ
from rest_framework import status as _drf_status
from rest_framework.permissions import AllowAny as _DRFAllowAny
from rest_framework.response import Response as _DRFResponse
from rest_framework.views import APIView as _DRFAPIView


def _normalize_reset_phone(raw_phone: str) -> str:
    digits = "".join(ch for ch in (raw_phone or "") if ch.isdigit())
    if digits.startswith("0") and len(digits) == 10:
        return f"254{digits[1:]}"
    return digits


def _find_reset_user(identifier: str, channel: str):
    UserModel = get_user_model()
    cleaned = (identifier or "").strip()
    if not cleaned:
        return None, ""

    if channel == PasswordResetCode.CHANNEL_PHONE:
        norm_phone = _normalize_reset_phone(cleaned)
        candidates = {cleaned, norm_phone}
        if norm_phone.startswith("254") and len(norm_phone) == 12:
            candidates.add("0" + norm_phone[3:])
            candidates.add("+" + norm_phone)

        query = _ResetQ()
        for val in candidates:
            if not val:
                continue
            if hasattr(UserModel, "phone"):
                query |= _ResetQ(phone=val)
            if hasattr(UserModel, "phone_number"):
                query |= _ResetQ(phone_number=val)

        if not query:
            return None, norm_phone
        return UserModel.objects.filter(query).first(), norm_phone

    email_clean = cleaned.lower()
    return UserModel.objects.filter(email__iexact=email_clean).first(), email_clean


def _send_password_reset_sms(phone: str, code: str) -> None:
    print(f"[SMS RESET] To: {phone} | Your password reset code is: {code}")


class ForgotPasswordRequestAPIView(_DRFAPIView):
    permission_classes = [_DRFAllowAny]

    def post(self, request):
        data = request.data or {}
        channel_raw = (data.get("channel") or "EMAIL").strip().upper()
        channel = (
            PasswordResetCode.CHANNEL_PHONE
            if channel_raw in {"PHONE", "SMS", "MPESA"}
            else PasswordResetCode.CHANNEL_EMAIL
        )
        identifier = (
            data.get("identifier")
            or data.get("email")
            or data.get("phone")
            or data.get("phone_number")
            or ""
        ).strip()

        if not identifier:
            return _DRFResponse(
                {"detail": "Please enter your email address or phone number."},
                status=_drf_status.HTTP_400_BAD_REQUEST,
            )

        user, destination = _find_reset_user(identifier, channel)

        neutral_msg = (
            f"If an account matches {destination or identifier}, a reset "
            f"{'code' if channel == PasswordResetCode.CHANNEL_PHONE else 'link and code'} has been sent."
        )

        if not user:
            return _DRFResponse({"detail": neutral_msg}, status=_drf_status.HTTP_200_OK)

        PasswordResetCode.objects.filter(user=user, is_used=False).update(is_used=True)

        code = f"{_reset_random.randint(100000, 999999)}"
        token = _reset_secrets.token_urlsafe(32)
        reset_record = PasswordResetCode.objects.create(
            user=user,
            channel=channel,
            destination=destination or getattr(user, "email", ""),
            code=code,
            token=token,
        )

        frontend_base = getattr(settings, "FRONTEND_URL", "http://localhost:5173").rstrip("/")
        reset_link = (
            f"{frontend_base}/reset-password?token={token}"
            f"&email={getattr(user, 'email', '')}"
        )

        if channel == PasswordResetCode.CHANNEL_PHONE:
            _send_password_reset_sms(reset_record.destination, code)
        else:
            recipient = getattr(user, "email", "") or destination
            if recipient:
                _reset_send_mail(
                    subject="Reset your password",
                    message=(
                        f"Use this 6-digit verification code to reset your password: {code}\n"
                        f"Or open this reset link:\n{reset_link}\n\n"
                        f"This code and link expire in 15 minutes."
                    ),
                    from_email=getattr(
                        settings, "DEFAULT_FROM_EMAIL", "noreply@example.com"
                    ),
                    recipient_list=[recipient],
                    fail_silently=True,
                )

        payload = {
            "detail": neutral_msg,
            "channel": channel,
            "destination": reset_record.destination,
            "token": token,
        }
        if settings.DEBUG:
            payload["debug_code"] = code
            payload["debug_reset_link"] = reset_link

        return _DRFResponse(payload, status=_drf_status.HTTP_200_OK)


class ResetPasswordConfirmAPIView(_DRFAPIView):
    permission_classes = [_DRFAllowAny]

    def post(self, request):
        data = request.data or {}
        token = (data.get("token") or "").strip()
        code = (data.get("code") or "").strip()
        identifier = (
            data.get("identifier")
            or data.get("email")
            or data.get("phone")
            or ""
        ).strip()
        new_password = data.get("new_password") or data.get("password") or ""
        confirm_password = data.get("confirm_password") or data.get("password_confirm")

        if not new_password or len(new_password) < 6:
            return _DRFResponse(
                {"new_password": ["Password must be at least 6 characters."]},
                status=_drf_status.HTTP_400_BAD_REQUEST,
            )

        if confirm_password is not None and new_password != confirm_password:
            return _DRFResponse(
                {"confirm_password": ["Passwords do not match."]},
                status=_drf_status.HTTP_400_BAD_REQUEST,
            )

        record = None
        if token:
            record = PasswordResetCode.objects.filter(token=token, is_used=False).first()
        elif code and identifier:
            norm_phone = _normalize_reset_phone(identifier)
            record = (
                PasswordResetCode.objects.filter(
                    code=code,
                    is_used=False,
                )
                .filter(
                    _ResetQ(destination__iexact=identifier)
                    | _ResetQ(destination=norm_phone)
                    | _ResetQ(user__email__iexact=identifier)
                )
                .first()
            )

        if not record or record.is_expired:
            return _DRFResponse(
                {
                    "detail": "Invalid or expired reset code/link. Please request a new one."
                },
                status=_drf_status.HTTP_400_BAD_REQUEST,
            )

        user = record.user
        user.set_password(new_password)
        user.save()

        record.is_used = True
        record.save(update_fields=["is_used"])

        return _DRFResponse(
            {
                "detail": "Password has been reset successfully. You can now sign in."
            },
            status=_drf_status.HTTP_200_OK,
        )


from django.contrib.auth import authenticate as _auth_authenticate
from django.db import IntegrityError as _AuthIntegrityError
from rest_framework.permissions import IsAuthenticated as _DRFIsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken as _JWT_RefreshToken


def _serialize_auth_user(user, full_name: str = "", phone: str = "") -> dict:
    resolved_name = (
        full_name
        or getattr(user, "full_name", "")
        or f"{getattr(user, 'first_name', '')} {getattr(user, 'last_name', '')}".strip()
        or getattr(user, "username", "")
    )
    resolved_phone = (
        phone
        or getattr(user, "phone", "")
        or getattr(user, "phone_number", "")
        or ""
    )
    return {
        "id": str(user.pk),
        "email": getattr(user, "email", ""),
        "username": getattr(user, "username", ""),
        "full_name": resolved_name,
        "phone": resolved_phone,
        "phone_number": resolved_phone,
        "role": getattr(user, "role", "LANDLORD"),
    }

class RegisterAPIView(_DRFAPIView):
    permission_classes = [_DRFAllowAny]
    authentication_classes = []

    def post(self, request):
        UserModel = get_user_model()
        data = request.data or {}

        # Get registration details
        email = (data.get("email") or "").strip().lower()
        password = data.get("password") or ""
        password_confirm = data.get("password_confirm")
        full_name = (
            data.get("full_name") or data.get("name") or ""
        ).strip()

        phone = _normalize_reset_phone(
            data.get("phone") or data.get("phone_number") or ""
        )

        role = (data.get("role") or "LANDLORD").strip().upper()

        # Validate required fields
        if not email or not password or not full_name or not phone:
            return _DRFResponse(
                {"detail": "Name, email, phone and password are required."},
                status=_drf_status.HTTP_400_BAD_REQUEST,
            )

        # Validate password confirmation
        if password_confirm is not None and password != password_confirm:
            return _DRFResponse(
                {"password_confirm": ["Passwords do not match."]},
                status=_drf_status.HTTP_400_BAD_REQUEST,
            )

        if len(password) < 6:
            return _DRFResponse(
                {"password": ["Password must be at least 6 characters."]},
                status=_drf_status.HTTP_400_BAD_REQUEST,
            )

        # Validate Kenyan phone number
        if not re.fullmatch(r"254[17]\d{8}", phone):
            return _DRFResponse(
                {"phone": ["Enter a valid Kenyan phone number."]},
                status=_drf_status.HTTP_400_BAD_REQUEST,
            )

        # Validate account role
        if role not in ("LANDLORD", "TENANT"):
            return _DRFResponse(
                {"role": ["Invalid account role."]},
                status=_drf_status.HTTP_400_BAD_REQUEST,
            )

        # Check existing email
        if UserModel.objects.filter(email__iexact=email).exists():
            return _DRFResponse(
                {"email": ["An account with this email already exists."]},
                status=_drf_status.HTTP_400_BAD_REQUEST,
            )

        # Check existing phone number
        if UserModel.objects.filter(phone_number=phone).exists():
            return _DRFResponse(
                {"phone": ["An account with this phone number already exists."]},
                status=_drf_status.HTTP_400_BAD_REQUEST,
            )

        # Generate a unique username
        base_username = (
            data.get("username") or email.split("@")[0]
        ).strip()

        candidate = base_username
        suffix = 1

        while UserModel.objects.filter(
            username__iexact=candidate
        ).exists():
            candidate = f"{base_username}_{suffix}"
            suffix += 1

        # Split full name
        name_parts = full_name.split(" ", 1)

        # Create all user fields together.
        # This prevents the unique phone_number blank-value error.
        create_kwargs = {
            "username": candidate,
            "email": email,
            "password": password,
            "full_name": full_name,
            "first_name": name_parts[0],
            "last_name": name_parts[1] if len(name_parts) > 1 else "",
            "phone": phone,
            "phone_number": phone,
            "role": role,
            "is_landlord": role == "LANDLORD",
            "is_tenant": role == "TENANT",
        }

        try:
            user = UserModel.objects.create_user(**create_kwargs)

        except _AuthIntegrityError:
            return _DRFResponse(
                {"detail": "An account with those details already exists."},
                status=_drf_status.HTTP_400_BAD_REQUEST,
            )

        except Exception:
            logger.exception("Registration failed.")

            return _DRFResponse(
                {"detail": "Registration failed. Please try again."},
                status=_drf_status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        # Generate JWT tokens
        refresh = _JWT_RefreshToken.for_user(user)

        return _DRFResponse(
            {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": _serialize_auth_user(
                    user,
                    full_name=full_name,
                    phone=phone,
                ),
            },
            status=_drf_status.HTTP_201_CREATED,
        )

class LoginAPIView(_DRFAPIView):
    permission_classes = [_DRFAllowAny]
    authentication_classes = []

    def post(self, request):
        UserModel = get_user_model()
        data = request.data or {}
        identifier = (
            data.get("email") or data.get("phone") or data.get("username") or ""
        ).strip()
        password = data.get("password") or ""

        if not identifier or not password:
            return _DRFResponse(
                {"detail": "Email and password are required."},
                status=_drf_status.HTTP_400_BAD_REQUEST,
            )

        user = None
        if "@" in identifier:
            matched = UserModel.objects.filter(email__iexact=identifier).first()
            if matched and matched.check_password(password) and matched.is_active:
                user = matched
        else:
            norm_phone = _normalize_reset_phone(identifier)
            q = _ResetQ()
            if hasattr(UserModel, "phone"):
                q |= _ResetQ(phone=identifier) | _ResetQ(phone=norm_phone)
            if hasattr(UserModel, "phone_number"):
                q |= _ResetQ(phone_number=identifier) | _ResetQ(phone_number=norm_phone)
            if hasattr(UserModel, "username"):
                q |= _ResetQ(username__iexact=identifier)
            if q:
                matched = UserModel.objects.filter(q).first()
                if matched and matched.check_password(password) and matched.is_active:
                    user = matched

        if user is None:
            username_field = getattr(UserModel, "USERNAME_FIELD", "username")
            if username_field != "username" or hasattr(UserModel, "username"):
                user = _auth_authenticate(
                    request, **{username_field: identifier}, password=password
                )

        if user is None:
            return _DRFResponse(
                {"detail": "Invalid credentials."},
                status=_drf_status.HTTP_401_UNAUTHORIZED,
            )

        refresh = _JWT_RefreshToken.for_user(user)
        return _DRFResponse(
            {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": _serialize_auth_user(user),
            },
            status=_drf_status.HTTP_200_OK,
        )
class CurrentUserAPIView(_DRFAPIView):
    permission_classes = [_DRFIsAuthenticated]

    def get(self, request):
        return _DRFResponse(
            _serialize_auth_user(request.user), status=_drf_status.HTTP_200_OK
        )
