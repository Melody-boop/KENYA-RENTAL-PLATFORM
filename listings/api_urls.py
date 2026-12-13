from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import api_views

urlpatterns = [
    path('auth/token/', TokenObtainPairView.as_view(), name='api_token_obtain_pair'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='api_token_refresh'),
    path('profile/', api_views.ProfileAPIView.as_view(), name='api_profile'),
    path('listings/', api_views.ListingListCreateAPIView.as_view(), name='api_listings'),
    path('listings/<uuid:pk>/', api_views.ListingDetailAPIView.as_view(), name='api_listing_detail'),
]