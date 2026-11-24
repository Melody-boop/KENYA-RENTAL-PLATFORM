import json
import re
from decimal import Decimal
from io import BytesIO
import tempfile
from unittest.mock import Mock, patch

from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .forms import RentalHouseForm
from .models import County, MpesaTransaction, Neighborhood, RentalHouse, RentalHousePhoto, Town, User


class MpesaPaymentFlowTests(TestCase):
	def setUp(self):
		self.user = User.objects.create_user(
			'254712345678',
			password='test-password',
			is_landlord=True,
			is_tenant=False,
		)
		self.listing = RentalHouse.objects.create(
			landlord=self.user,
			title='Test rental',
			housing_type='BEDSITTER',
			monthly_rent='10000.00',
			contact_phone='254712345678',
		)
		self.payment = MpesaTransaction.objects.create(
			listing=self.listing,
			phone_number='254712345678',
			amount='100.00',
			checkout_request_id='ws_CO_test_001',
		)

	def post_callback(self, result_code, description='Gateway result', receipt=None):
		items = [{'Name': 'MpesaReceiptNumber', 'Value': receipt}] if receipt else []
		payload = {
			'Body': {
				'stkCallback': {
					'CheckoutRequestID': self.payment.checkout_request_id,
					'ResultCode': result_code,
					'ResultDesc': description,
					'CallbackMetadata': {'Item': items},
				},
			},
		}
		return self.client.post(
			reverse('mpesa_callback'),
			data=json.dumps(payload),
			content_type='application/json',
		)

	def test_success_callback_verifies_listing_and_is_idempotent(self):
		response = self.post_callback(0, receipt='QC85XYZ123')
		self.assertEqual(response.status_code, 200)
		self.payment.refresh_from_db()
		self.listing.refresh_from_db()
		self.assertEqual(self.payment.status, 'completed')
		self.assertEqual(self.payment.mpesa_receipt_number, 'QC85XYZ123')
		self.assertTrue(self.listing.is_verified)
		self.assertEqual(self.listing.status, 'ACTIVE')

		self.post_callback(1032, 'Late duplicate cancellation')
		self.payment.refresh_from_db()
		self.assertEqual(self.payment.status, 'completed')

	def test_cancelled_timeout_and_failure_callbacks_are_distinct(self):
		for result_code, expected_status, expected_desc in [
			(1032, 'cancelled', 'Request cancelled by user.'),
			(1037, 'timeout', 'Prompt timed out / user unreachable.'),
			(1019, 'timeout', 'Prompt timed out / user unreachable.'),
			(2001, 'failed', 'Insufficient funds'),
		]:
			with self.subTest(result_code=result_code):
				self.payment.status = 'pending'
				self.payment.save(update_fields=['status'])
				self.post_callback(result_code, expected_desc if result_code == 2001 else 'ignored')
				self.payment.refresh_from_db()
				self.assertEqual(self.payment.status, expected_status)
				self.assertEqual(self.payment.result_desc, expected_desc)

	def test_status_endpoint_is_limited_to_listing_owner(self):
		self.client.force_login(self.user)
		response = self.client.get(reverse(
			'check_mpesa_status',
			args=[self.listing.pk, self.payment.checkout_request_id],
		))
		self.assertEqual(response.status_code, 200)
		self.assertEqual(response.json()['status'], 'pending')

	@override_settings(
		MPESA_CALLBACK_URL='https://callback.example/mpesa/callback/',
		MPESA_ENVIRONMENT='sandbox',
		MPESA_SHORTCODE='174379',
		MPESA_CONSUMER_KEY='test-consumer-key',
		MPESA_CONSUMER_SECRET='test-consumer-secret',
		MPESA_PASSKEY='test-passkey',
	)
	@patch('listings.views.get_daraja_access_token', return_value='test-access-token')
	@patch('listings.views.requests.post')
	def test_stk_request_is_fixed_listing_fee_and_never_approves_from_request_response(
		self,
		mock_post,
		mock_access_token,
	):
		mock_response = Mock()
		mock_response.raise_for_status.return_value = None
		mock_response.json.return_value = {
			'ResponseCode': '0',
			'CheckoutRequestID': 'ws_CO_listing_fee_test',
			'MerchantRequestID': 'merchant_listing_fee_test',
			'ResponseDescription': 'Accepted for processing',
		}
		mock_post.return_value = mock_response
		self.client.force_login(self.user)
		self.payment.status = 'failed'
		self.payment.save(update_fields=['status'])

		response = self.client.post(
			reverse('listing_detail', args=[self.listing.pk]),
			{'phone_number': '254712345678'},
		)
		self.assertRedirects(response, reverse('listing_payment', args=[self.listing.pk]))
		payload = mock_post.call_args.kwargs['json']
		self.assertEqual(payload['Amount'], 100)
		self.assertEqual(payload['TransactionDesc'], 'Listing Verification Fee')
		self.assertEqual(payload['AccountReference'], f'House_{str(self.listing.pk)[:6]}')
		payment = MpesaTransaction.objects.get(checkout_request_id='ws_CO_listing_fee_test')
		self.assertEqual(payment.amount, Decimal('100.00'))
		self.assertEqual(payment.status, 'pending')
		self.listing.refresh_from_db()
		self.assertFalse(self.listing.is_verified)
		self.assertNotEqual(self.listing.status, 'ACTIVE')

		duplicate = self.client.post(
			reverse('listing_detail', args=[self.listing.pk]),
			{'phone_number': '254712345678'},
		)
		self.assertRedirects(duplicate, reverse('listing_payment', args=[self.listing.pk]))
		self.assertEqual(mock_post.call_count, 1)

	@override_settings(
		MPESA_CONSUMER_KEY='',
		MPESA_CONSUMER_SECRET='',
		MPESA_PASSKEY='',
	)
	@patch('listings.views.requests.get')
	def test_missing_daraja_credentials_fail_preflight_without_network_call(self, mock_get):
		from listings.views import get_daraja_access_token, get_mpesa_configuration_error

		self.assertIn('MPESA_CONSUMER_KEY', get_mpesa_configuration_error())
		self.assertIsNone(get_daraja_access_token())
		mock_get.assert_not_called()

	def test_manual_sms_submission_is_pending_review_and_receipt_is_unique(self):
		self.client.force_login(self.user)
		response = self.client.post(
			reverse('verify_manual_mpesa', args=[self.listing.pk]),
			{'sms_message': 'QC85XYZ123 Confirmed. Ksh100.00 sent to KenyaRentals.'},
		)
		self.assertRedirects(response, reverse('listing_detail', args=[self.listing.pk]))
		manual_payment = MpesaTransaction.objects.get(mpesa_receipt_number='QC85XYZ123')
		self.assertEqual(manual_payment.status, 'pending')
		self.assertEqual(manual_payment.verification_method, 'manual')
		self.listing.refresh_from_db()
		self.assertFalse(self.listing.is_verified)

		duplicate_response = self.client.post(
			reverse('verify_manual_mpesa', args=[self.listing.pk]),
			{'sms_message': 'QC85XYZ123 Confirmed. KES 100 paid.'},
		)
		self.assertRedirects(duplicate_response, reverse('verify_manual_mpesa_page', args=[self.listing.pk]))
		self.assertEqual(MpesaTransaction.objects.filter(mpesa_receipt_number='QC85XYZ123').count(), 1)

	def test_manual_sms_rejects_amount_below_minimum(self):
		self.client.force_login(self.user)
		self.client.post(
			reverse('verify_manual_mpesa', args=[self.listing.pk]),
			{'sms_message': 'QC85XYZ123 Confirmed. KES 50 paid.'},
		)
		self.assertFalse(MpesaTransaction.objects.filter(mpesa_receipt_number='QC85XYZ123').exists())


class TenantAuthenticationTests(TestCase):
	def test_tenant_can_register_and_sign_in_without_phone_number(self):
		registration = self.client.post(reverse('tenant_register'), {
			'email': 'tenant@example.com',
			'password': 'Example!Pass12345',
			'confirm_password': 'Example!Pass12345',
		})
		self.assertEqual(registration.status_code, 302)
		self.assertRedirects(registration, reverse('home'))

		user = User.objects.get(email='tenant@example.com')
		self.assertIsNone(user.phone_number)
		self.assertTrue(user.is_tenant)
		self.assertFalse(user.is_landlord)

		self.client.logout()
		login_response = self.client.post(reverse('tenant_login'), {
			'email': 'TENANT@example.com',
			'password': 'Example!Pass12345',
			'next': reverse('home'),
		})
		self.assertRedirects(login_response, reverse('home'))
		self.assertEqual(self.client.session['_auth_user_id'], str(user.pk))

	def test_tenant_login_rejects_external_next_url(self):
		User.objects.create_user(
			email='tenant@example.com',
			password='Example!Pass12345',
			is_tenant=True,
		)
		response = self.client.post(reverse('tenant_login'), {
			'email': 'tenant@example.com',
			'password': 'Example!Pass12345',
			'next': 'https://outside.example/',
		})
		self.assertRedirects(response, reverse('home'))

	def test_landlord_registration_keeps_phone_login_and_saves_email(self):
		response = self.client.post(reverse('register'), {
			'full_name': 'Test Landlord',
			'email': 'landlord@example.com',
			'phone_number': '254712345679',
			'password': 'Example!Pass12345',
			'confirm_password': 'Example!Pass12345',
			'terms': 'on',
		})
		self.assertEqual(response.status_code, 302)
		self.assertEqual(response.url, reverse('landlord_dashboard'))
		user = User.objects.get(email='landlord@example.com')
		self.assertEqual(user.phone_number, '254712345679')
		self.assertTrue(user.is_landlord)
		self.assertFalse(user.is_tenant)


@override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
class TenantPasswordResetTests(TestCase):
	def setUp(self):
		self.tenant = User.objects.create_user(
			email='forgot-tenant@example.com',
			password='Example!Pass12345',
			is_tenant=True,
		)

	def test_tenant_login_has_forgot_password_link(self):
		response = self.client.get(reverse('tenant_login'))
		self.assertContains(response, reverse('tenant_password_reset'))
		self.assertContains(response, 'Forgot password?')

	def test_tenant_can_reset_password_from_email_link(self):
		response = self.client.post(reverse('tenant_password_reset'), {
			'email': self.tenant.email,
		})
		self.assertRedirects(response, reverse('tenant_password_reset_done'))
		self.assertEqual(len(mail.outbox), 1)
		self.assertIn(self.tenant.email, mail.outbox[0].to)

		match = re.search(
			r'http://[^/]+(/tenant/password-reset/confirm/[^\s]+)',
			mail.outbox[0].body,
		)
		self.assertIsNotNone(match)
		reset_url = match.group(1).strip()
		reset_page = self.client.get(reset_url, follow=True)
		self.assertEqual(reset_page.status_code, 200)
		self.assertContains(reset_page, 'Choose a new password')

		password_response = self.client.post(reset_page.request['PATH_INFO'], {
			'new_password1': 'NewExample!Pass67890',
			'new_password2': 'NewExample!Pass67890',
		})
		self.assertRedirects(password_response, reverse('tenant_password_reset_complete'))
		self.tenant.refresh_from_db()
		self.assertTrue(self.tenant.check_password('NewExample!Pass67890'))

	def test_reset_request_does_not_send_email_to_landlord_account(self):
		User.objects.create_user(
			'254700000001',
			email='landlord-reset@example.com',
			password='Example!Pass12345',
			is_landlord=True,
			is_tenant=False,
		)
		response = self.client.post(reverse('tenant_password_reset'), {
			'email': 'landlord-reset@example.com',
		})
		self.assertRedirects(response, reverse('tenant_password_reset_done'))
		self.assertEqual(len(mail.outbox), 0)


class LandlordProfileSettingsTests(TestCase):
	def setUp(self):
		self.landlord = User.objects.create_user(
			'254712345686',
			password='Example!Pass12345',
			first_name='Grace',
			last_name='Wanjiku',
			email='grace@example.com',
			is_landlord=True,
			is_tenant=False,
		)
		self.other_landlord = User.objects.create_user(
			'254712345687',
			password='Example!Pass12345',
			email='other@example.com',
			is_landlord=True,
			is_tenant=False,
		)
		self.client.force_login(self.landlord)

	def test_landlord_can_update_own_name_email_and_contact_phone(self):
		response = self.client.post(reverse('profile_edit'), {
			'form_type': 'profile',
			'full_name': 'Grace Akinyi Wanjiku',
			'email': 'GRACE.NEW@example.com',
			'phone_number': '254712345688',
		})
		self.assertRedirects(response, reverse('profile_edit'))
		self.landlord.refresh_from_db()
		self.assertEqual(self.landlord.first_name, 'Grace')
		self.assertEqual(self.landlord.last_name, 'Akinyi Wanjiku')
		self.assertEqual(self.landlord.email, 'grace.new@example.com')
		self.assertEqual(self.landlord.phone_number, '254712345688')

	def test_duplicate_email_and_invalid_phone_are_rejected(self):
		response = self.client.post(reverse('profile_edit'), {
			'form_type': 'profile',
			'full_name': 'Grace Wanjiku',
			'email': self.other_landlord.email,
			'phone_number': '0712345678',
		})
		self.assertEqual(response.status_code, 200)
		self.assertIn('email', response.context['form'].errors)
		self.assertIn('phone_number', response.context['form'].errors)

	def test_other_account_cannot_edit_landlord_profile(self):
		self.client.force_login(self.other_landlord)
		response = self.client.post(reverse('profile_edit'), {
			'form_type': 'profile',
			'full_name': 'Changed Name',
			'email': 'other@example.com',
			'phone_number': '254712345687',
		})
		self.assertRedirects(response, reverse('profile_edit'))
		self.landlord.refresh_from_db()
		self.assertEqual(self.landlord.first_name, 'Grace')

	def test_password_change_requires_current_password_and_keeps_session(self):
		invalid = self.client.post(reverse('profile_edit'), {
			'form_type': 'password',
			'old_password': 'wrong-password',
			'new_password1': 'Changed!Password123',
			'new_password2': 'Changed!Password123',
		})
		self.assertEqual(invalid.status_code, 200)
		self.assertIn('old_password', invalid.context['password_form'].errors)

		response = self.client.post(reverse('profile_edit'), {
			'form_type': 'password',
			'old_password': 'Example!Pass12345',
			'new_password1': 'Changed!Password123',
			'new_password2': 'Changed!Password123',
		})
		self.assertRedirects(response, reverse('profile_edit'))
		self.landlord.refresh_from_db()
		self.assertTrue(self.landlord.check_password('Changed!Password123'))
		self.assertEqual(str(self.client.session['_auth_user_id']), str(self.landlord.pk))


class ListingContactPrivacyTests(TestCase):
	def setUp(self):
		self.landlord = User.objects.create_user(
			'254712345680',
			password='Example!Pass12345',
			is_landlord=True,
			is_tenant=False,
		)
		self.listing = RentalHouse.objects.create(
			landlord=self.landlord,
			title='Private contact rental',
			housing_type='BEDSITTER',
			monthly_rent='10000.00',
			contact_phone='254712345699',
			whatsapp_phone='254712345698',
			is_verified=True,
		)

	def test_anonymous_visitor_sees_interest_prompt_not_contact_details(self):
		response = self.client.get(reverse('listing_detail', args=[self.listing.pk]))
		self.assertContains(response, 'Interested in this property?')
		self.assertNotContains(response, '254712345699')
		self.assertNotContains(response, '254712345698')

	def test_landlord_does_not_get_contact_unlock(self):
		self.client.force_login(self.landlord)
		response = self.client.get(reverse('listing_detail', args=[self.listing.pk]))
		self.assertNotContains(response, 'Interested in this property?')
		self.assertNotContains(response, 'Tenant Sign In')
		self.assertNotContains(response, '254712345699')

	def test_tenant_can_view_landlord_contact_details(self):
		tenant = User.objects.create_user(
			email='tenant-contact@example.com',
			password='Example!Pass12345',
			is_tenant=True,
		)
		self.client.force_login(tenant)
		response = self.client.get(reverse('listing_detail', args=[self.listing.pk]))
		self.assertContains(response, '254712345699')
		self.assertContains(response, '254712345698')


class ListingManagementTests(TestCase):
	def setUp(self):
		self.landlord = User.objects.create_user(
			'254712345680',
			password='Example!Pass12345',
			is_landlord=True,
			is_tenant=False,
		)
		self.other_landlord = User.objects.create_user(
			'254712345681',
			password='Example!Pass12345',
			is_landlord=True,
			is_tenant=False,
		)
		self.listing = RentalHouse.objects.create(
			landlord=self.landlord,
			title='Available test home',
			housing_type='BEDSITTER',
			monthly_rent='10000.00',
			contact_phone='254712345699',
			is_verified=True,
			status='ACTIVE',
		)

	def test_marking_taken_removes_listing_from_public_search(self):
		self.client.force_login(self.landlord)
		response = self.client.post(
			reverse('update_listing_status', args=[self.listing.pk]),
			{'status': 'OCCUPIED'},
		)
		self.assertRedirects(response, reverse('landlord_dashboard'))
		self.listing.refresh_from_db()
		self.assertEqual(self.listing.status, 'OCCUPIED')
		public_response = self.client.get(reverse('home'))
		self.assertNotContains(public_response, 'Available test home')
		self.client.logout()
		detail_response = self.client.get(reverse('listing_detail', args=[self.listing.pk]))
		self.assertRedirects(detail_response, reverse('home'))

	def test_verified_legacy_pending_listing_remains_public(self):
		self.listing.status = 'PENDING'
		self.listing.save(update_fields=['status'])
		self.assertContains(self.client.get(reverse('home')), 'Available test home')

	def test_marking_taken_listing_available_restores_public_listing(self):
		self.client.force_login(self.landlord)
		self.client.post(
			reverse('update_listing_status', args=[self.listing.pk]),
			{'status': 'OCCUPIED'},
		)
		self.client.post(
			reverse('update_listing_status', args=[self.listing.pk]),
			{'status': 'ACTIVE'},
		)
		self.assertContains(self.client.get(reverse('home')), 'Available test home')

	def test_another_landlord_cannot_change_or_delete_listing(self):
		self.client.force_login(self.other_landlord)
		status_response = self.client.post(
			reverse('update_listing_status', args=[self.listing.pk]),
			{'status': 'OCCUPIED'},
		)
		delete_response = self.client.post(reverse('delete_listing', args=[self.listing.pk]))
		self.assertEqual(status_response.status_code, 404)
		self.assertEqual(delete_response.status_code, 404)
		self.assertTrue(RentalHouse.objects.filter(pk=self.listing.pk).exists())

	def test_delete_removes_listing_from_database_and_public_search(self):
		self.client.force_login(self.landlord)
		response = self.client.post(reverse('delete_listing', args=[self.listing.pk]))
		self.assertRedirects(response, reverse('landlord_dashboard'))
		self.assertFalse(RentalHouse.objects.filter(pk=self.listing.pk).exists())
		self.assertNotContains(self.client.get(reverse('home')), 'Available test home')


class LandlordDashboardTests(TestCase):
	def setUp(self):
		self.landlord = User.objects.create_user(
			'254712345682',
			password='Example!Pass12345',
			first_name='Amina',
			last_name='Njeri',
			is_landlord=True,
			is_tenant=False,
		)
		RentalHouse.objects.create(
			landlord=self.landlord,
			title='Published home',
			housing_type='BEDSITTER',
			monthly_rent='10000.00',
			contact_phone='254712345690',
			is_verified=True,
			status='ACTIVE',
		)
		RentalHouse.objects.create(
			landlord=self.landlord,
			title='Unpublished home',
			housing_type='SINGLE',
			monthly_rent='5000.00',
			contact_phone='254712345690',
			is_verified=False,
			status='PENDING',
		)
		RentalHouse.objects.create(
			landlord=self.landlord,
			title='Unavailable home',
			housing_type='1BR',
			monthly_rent='15000.00',
			contact_phone='254712345690',
			is_verified=True,
			status='OCCUPIED',
		)

	def test_dashboard_shows_database_counts_and_landlord_navigation(self):
		self.client.force_login(self.landlord)
		response = self.client.get(reverse('landlord_dashboard'))
		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'Welcome back, Amina')
		self.assertContains(response, 'Total Properties')
		self.assertContains(response, 'Published Properties')
		self.assertContains(response, 'Unpublished Properties')
		self.assertContains(response, 'Unavailable Properties')
		self.assertContains(response, 'Listing Payments')
		self.assertContains(response, 'My Profile')
		self.assertContains(response, 'Visit Website')
		self.assertEqual(response.context['total_count'], 3)
		self.assertEqual(response.context['published_count'], 1)
		self.assertEqual(response.context['unpublished_count'], 1)
		self.assertEqual(response.context['unavailable_count'], 1)

	def test_dashboard_renders_actual_listing_payment_history(self):
		payment_listing = RentalHouse.objects.create(
			landlord=self.landlord,
			title='Payment history home',
			housing_type='BEDSITTER',
			monthly_rent='10000.00',
			contact_phone='254712345690',
		)
		MpesaTransaction.objects.create(
			listing=payment_listing,
			phone_number='254712345690',
			amount='100.00',
			checkout_request_id='ws_CO_history_123',
			mpesa_receipt_number='QH51JKL456',
			status='completed',
		)
		self.client.force_login(self.landlord)
		response = self.client.get(reverse('landlord_dashboard'))
		self.assertContains(response, 'Listing payment history')
		self.assertContains(response, 'Payment history home')
		self.assertContains(response, 'QH51JKL456')
		self.assertContains(response, 'KSh 100.00')


class LandlordPropertyDashboardTests(TestCase):
	def setUp(self):
		self.landlord = User.objects.create_user(
			'254712345683', password='Example!Pass12345', is_landlord=True, is_tenant=False,
		)
		self.other_landlord = User.objects.create_user(
			'254712345684', password='Example!Pass12345', is_landlord=True, is_tenant=False,
		)
		self.county = County.objects.create(name='Nairobi')
		self.town = Town.objects.create(name='Westlands', county=self.county)
		self.neighborhood = Neighborhood.objects.create(name='Parklands', town=self.town)
		self.listing = RentalHouse.objects.create(
			landlord=self.landlord,
			town=self.town,
			neighborhood=self.neighborhood,
			title='Parklands Bedsitter',
			housing_type='BEDSITTER',
			monthly_rent='18000.00',
			contact_phone='254712345690',
			is_verified=True,
			status='ACTIVE',
		)
		self.client.force_login(self.landlord)

	def test_search_location_and_type_filter_are_scoped_to_owner(self):
		response = self.client.get(reverse('landlord_dashboard'), {
			'q': 'Parklands',
			'type': 'BEDSITTER',
		})
		self.assertEqual(response.status_code, 200)
		self.assertEqual(len(response.context['page_obj'].object_list), 1)
		self.assertEqual(response.context['page_obj'].object_list[0], self.listing)

		no_match = self.client.get(reverse('landlord_dashboard'), {'q': 'Mombasa'})
		self.assertEqual(len(no_match.context['page_obj'].object_list), 0)

	def test_publication_and_availability_filters_work_independently(self):
		self.listing.status = 'OCCUPIED'
		self.listing.save(update_fields=['status'])
		published = self.client.get(reverse('landlord_dashboard'), {'publication': 'published'})
		unavailable = self.client.get(reverse('landlord_dashboard'), {'availability': 'unavailable'})
		available = self.client.get(reverse('landlord_dashboard'), {'availability': 'available'})
		self.assertEqual(len(published.context['page_obj'].object_list), 1)
		self.assertEqual(len(unavailable.context['page_obj'].object_list), 1)
		self.assertEqual(len(available.context['page_obj'].object_list), 0)

	def test_oldest_sort_and_pagination(self):
		for index in range(11):
			RentalHouse.objects.create(
				landlord=self.landlord,
				title=f'Extra property {index}',
				housing_type='SINGLE',
				monthly_rent='5000.00',
				contact_phone='254712345691',
			)
		newest = self.client.get(reverse('landlord_dashboard'))
		oldest = self.client.get(reverse('landlord_dashboard'), {'sort': 'oldest'})
		second_page = self.client.get(reverse('landlord_dashboard'), {'page': 2})
		self.assertEqual(newest.context['paginator'].num_pages, 2)
		self.assertEqual(len(newest.context['page_obj'].object_list), 10)
		self.assertEqual(oldest.context['page_obj'].object_list[0].title, 'Parklands Bedsitter')
		self.assertEqual(second_page.context['page_obj'].number, 2)

	def test_owner_can_edit_property_and_other_landlord_cannot(self):
		edit_url = reverse('edit_listing', args=[self.listing.pk])
		self.assertEqual(self.client.get(edit_url).status_code, 200)
		response = self.client.post(edit_url, {
			'county': str(self.county.pk),
			'town': str(self.town.pk),
			'neighborhood': str(self.neighborhood.pk),
			'title': 'Updated Parklands Bedsitter',
			'housing_type': 'BEDSITTER',
			'monthly_rent': '19000.00',
			'description': 'Updated details',
			'availability_option': 'NOW',
			'contact_phone': '254712345690',
			'whatsapp_phone': '',
		})
		self.assertRedirects(response, reverse('landlord_dashboard'))
		self.listing.refresh_from_db()
		self.assertEqual(self.listing.title, 'Updated Parklands Bedsitter')

		self.client.force_login(self.other_landlord)
		self.assertEqual(self.client.get(edit_url).status_code, 404)
		denied = self.client.post(edit_url, {'title': 'Not mine'})
		self.assertEqual(denied.status_code, 404)
		self.listing.refresh_from_db()
		self.assertEqual(self.listing.title, 'Updated Parklands Bedsitter')


class RentalHouseFormTests(TestCase):
	def setUp(self):
		self.county = County.objects.create(name='Kiambu')
		self.town = Town.objects.create(name='Ruaka', county=self.county)
		self.neighborhood = Neighborhood.objects.create(name='Mimosa', town=self.town)
		self.landlord = User.objects.create_user(
			'254712345685', password='Example!Pass12345', is_landlord=True, is_tenant=False,
		)

	def valid_data(self, **overrides):
		data = {
			'county': str(self.county.pk),
			'town': str(self.town.pk),
			'neighborhood': str(self.neighborhood.pk),
			'title': 'Sunny apartment near shops',
			'housing_type': '2BR',
			'monthly_rent': '25000.00',
			'description': 'Bright rooms with reliable water and secure access.',
			'bedrooms': '2',
			'bathrooms': '1',
			'toilets': '1',
			'furnishing_status': 'PART_FURNISHED',
			'floor_number': '2',
			'size_sqm': '68.50',
			'parking_available': 'on',
			'amenities': ['water', 'cctv', 'internet'],
			'security_deposit': '25000.00',
			'availability_option': 'NOW',
			'minimum_rental_months': '6',
			'rental_requirements': 'References preferred.',
			'viewing_instructions': 'Arrange a visit by phone.',
			'street_building': 'Garden Court',
			'nearby_landmark': 'Near Two Rivers Mall',
			'directions': 'Use the north entrance.',
			'contact_phone': '254712345685',
			'whatsapp_phone': '',
		}
		data.update(overrides)
		return data

	def test_form_validates_and_saves_property_details(self):
		form = RentalHouseForm(self.valid_data())
		self.assertTrue(form.is_valid(), form.errors)
		listing = form.save(commit=False)
		listing.landlord = self.landlord
		listing.save()
		self.assertEqual(listing.amenities, ['water', 'cctv', 'internet'])
		self.assertEqual(listing.monthly_rent, Decimal('25000.00'))
		self.assertEqual(listing.bedrooms, 2)
		self.assertEqual(listing.nearby_landmark, 'Near Two Rivers Mall')

	def test_monthly_rent_must_be_positive_and_deposit_nonnegative(self):
		bad_rent = RentalHouseForm(self.valid_data(monthly_rent='0'))
		self.assertFalse(bad_rent.is_valid())
		self.assertIn('monthly_rent', bad_rent.errors)

		negative_deposit = RentalHouseForm(self.valid_data(security_deposit='-1'))
		self.assertFalse(negative_deposit.is_valid())
		self.assertIn('security_deposit', negative_deposit.errors)

	def test_date_based_availability_requires_a_date(self):
		form = RentalHouseForm(self.valid_data(availability_option='FROM_DATE', available_from=''))
		self.assertFalse(form.is_valid())
		self.assertIn('available_from', form.errors)

		valid_form = RentalHouseForm(self.valid_data(availability_option='FROM_DATE', available_from='2026-12-01'))
		self.assertTrue(valid_form.is_valid(), valid_form.errors)

	def test_multiple_photo_limit_is_validated(self):
		from django.core.files.uploadedfile import SimpleUploadedFile
		photos = [SimpleUploadedFile(f'photo-{index}.jpg', b'not-checked-because-limit', content_type='image/jpeg') for index in range(11)]
		form = RentalHouseForm(self.valid_data(), files={'photos': photos})
		self.assertFalse(form.is_valid())
		self.assertIn('photos', form.errors)

	def test_create_view_persists_submitted_property_details(self):
		self.client.force_login(self.landlord)
		response = self.client.post(reverse('create_listing'), self.valid_data())
		self.assertRedirects(response, reverse('listing_payment', args=[RentalHouse.objects.get(title='Sunny apartment near shops').pk]))
		listing = RentalHouse.objects.get(title='Sunny apartment near shops')
		self.assertEqual(listing.landlord, self.landlord)
		self.assertEqual(listing.amenities, ['water', 'cctv', 'internet'])
		self.assertEqual(listing.security_deposit, Decimal('25000.00'))

	def test_add_property_page_has_review_and_photo_upload_sections(self):
		self.client.force_login(self.landlord)
		response = self.client.get(reverse('create_listing'))
		self.assertContains(response, 'Utilities and amenities')
		self.assertContains(response, 'Additional photographs')
		self.assertContains(response, 'Review property')
		self.assertContains(response, 'reviewConfirmed')

	def test_create_view_saves_multiple_uploaded_photos(self):
		from django.core.files.uploadedfile import SimpleUploadedFile

		photo_files = []
		for filename in ('cover.png', 'living-room.png', 'kitchen.png'):
			buffer = BytesIO()
			Image.new('RGB', (4, 4), color='white').save(buffer, format='PNG')
			photo_files.append(SimpleUploadedFile(filename, buffer.getvalue(), content_type='image/png'))

		with tempfile.TemporaryDirectory() as media_root:
			with override_settings(MEDIA_ROOT=media_root):
				self.client.force_login(self.landlord)
				response = self.client.post(
					reverse('create_listing'),
					{**self.valid_data(), 'photos': photo_files},
				)
		self.assertEqual(response.status_code, 302)
		listing = RentalHouse.objects.get(title='Sunny apartment near shops')
		self.assertTrue(listing.image.name.endswith('cover.png'))
		self.assertEqual(RentalHousePhoto.objects.filter(listing=listing).count(), 2)
