# listings/urls.py
from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

urlpatterns = [
    # Public & Informational
    path('', views.landing_page_view, name='landing'),
    path('browse/', views.home_view, name='home'),
    path('terms/', views.terms_of_service_view, name='terms_of_service'),
    path('privacy/', views.privacy_policy_view, name='privacy_policy'),

    # Authentication
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Landlord Dashboard & Property CRUD
    path('dashboard/', views.landlord_dashboard, name='landlord_dashboard'),
    path('profile/edit/', views.profile_edit_view, name='profile_edit'),
    path('create/', views.create_listing_view, name='add_property'),
    path(
        'listing/<uuid:pk>/',
        views.listing_detail_view,
        name='listing_detail',
    ),

    # Dynamic AJAX Cascades & Webhooks
    path('ajax/load-towns/', views.load_towns, name='ajax_load_towns'),
    path(
        'ajax/load-neighborhoods/',
        views.load_neighborhoods,
        name='ajax_load_neighborhoods',
    ),
    path('mpesa/callback/', views.mpesa_callback, name='mpesa_callback'),

    # Password Reset
    path(
        'password-reset/',
        auth_views.PasswordResetView.as_view(
            template_name='registration/password_reset_form.html'
        ),
        name='password_reset',
    ),
]