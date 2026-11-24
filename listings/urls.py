from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

urlpatterns = [
    path('', views.landing_page_view, name='landing'),
    path('browse/', views.home_view, name='home'),
    path('terms/', views.terms_of_service_view, name='terms_of_service'),
    path('privacy/', views.privacy_policy_view, name='privacy_policy'),
    path('listing/<uuid:pk>/payment/status/', views.payment_status, name='payment_status'),

    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('tenant/login/', views.tenant_login_view, name='tenant_login'),
    path('tenant/register/', views.tenant_register_view, name='tenant_register'),
    path('logout/', views.logout_view, name='logout'),

    path('dashboard/', views.landlord_dashboard, name='landlord_dashboard'),
    path('dashboard/properties/<uuid:pk>/edit/', views.edit_listing_view, name='edit_listing'),
    path('profile/edit/', views.profile_edit_view, name='profile_edit'),
    path('create/', views.create_listing_view, name='create_listing'),

    path('listing/<uuid:pk>/payment/', views.listing_payment_view, name='listing_payment'),
    path('listing/<uuid:pk>/', views.listing_detail_view, name='listing_detail'),
    path('listing/<uuid:pk>/status/', views.update_listing_status, name='update_listing_status'),
    path('listing/<uuid:pk>/delete/', views.delete_listing, name='delete_listing'),
    path('listing/<uuid:pk>/payment/manual/', views.verify_manual_mpesa_page, name='verify_manual_mpesa_page'),
    path('listing/<uuid:pk>/payment/manual/submit/', views.verify_manual_mpesa, name='verify_manual_mpesa'),
    path(
        'listing/<uuid:pk>/payment/<str:checkout_request_id>/status/',
        views.check_mpesa_status,
        name='check_mpesa_status',
    ),
    path(
        'listing/<uuid:pk>/payment/<str:checkout_request_id>/cancel/',
        views.cancel_mpesa_payment,
        name='cancel_mpesa_payment',
    ),

    path('ajax/load-towns/', views.load_towns, name='ajax_load_towns'),
    path('ajax/load-neighborhoods/', views.load_neighborhoods, name='ajax_load_neighborhoods'),

    path('mpesa/callback/', views.mpesa_callback, name='mpesa_callback'),

    path(
        'password-reset/',
        auth_views.PasswordResetView.as_view(
            template_name='registration/password_reset_form.html',
        ),
        name='password_reset',
    ),
    path(
        'password-reset/done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='registration/password_reset_done.html',
        ),
        name='password_reset_done',
    ),
    path(
        'reset/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='registration/password_reset_confirm.html',
        ),
        name='password_reset_confirm',
    ),
    path(
        'reset/done/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='registration/password_reset_complete.html',
        ),
        name='password_reset_complete',
    ),
]