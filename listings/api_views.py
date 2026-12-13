import base64
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import permissions, status
from rest_framework.authentication import SessionAuthentication, TokenAuthentication
from rest_framework.authtoken.models import Token
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication

from .models import County, Neighborhood, RentalHouse, RentalHousePhoto, Town
from .serializers import (
    RentalHouseSerializer,
    RentalHousePhotoSerializer,
    UserProfileSerializer,
)
from .serializers import ViewingInquirySerializer
from .models import ViewingInquiry

User = get_user_model()

DEFAULT_AUTH = [TokenAuthentication, JWTAuthentication, SessionAuthentication]

class ApiLandlordDashboardView(APIView):
    authentication_classes = DEFAULT_AUTH
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user_properties = RentalHouse.objects.filter(landlord=request.user)

        total_count = user_properties.count()
        published_count = user_properties.filter(status="ACTIVE").count()
        unpublished_count = user_properties.filter(status="PENDING").count()
        unavailable_count = user_properties.filter(status="OCCUPIED").count()

        search_query = request.GET.get("q", "").strip()
        property_type = request.GET.get("type", "").strip()
        publication_status = request.GET.get("publication", "").strip()
        availability = request.GET.get("availability", "").strip()
        sort_order = "oldest" if request.GET.get("sort") == "oldest" else "newest"

        qs = user_properties.select_related("town", "town__county", "neighborhood")
        if search_query:
            qs = qs.filter(
                Q(title__icontains=search_query)
                | Q(neighborhood__name__icontains=search_query)
                | Q(town__name__icontains=search_query)
                | Q(town__county__name__icontains=search_query)
            )
        if property_type:
            qs = qs.filter(housing_type=property_type)
        if publication_status == "published":
            qs = qs.filter(status="ACTIVE")
        elif publication_status == "unpublished":
            qs = qs.filter(status="PENDING")

        if availability == "available":
            qs = qs.filter(status="ACTIVE")
        elif availability == "unavailable":
            qs = qs.filter(status="OCCUPIED")
        qs = qs.order_by("created_at" if sort_order == "oldest" else "-created_at")
        inquiries_qs = (ViewingInquiry.objects.filter(listing__landlord=request.user)
                         .select_related("listing")
                         .order_by("-created_at"))
        transaction_qs = (MpesaTransaction.objects.filter(listing__landlord=request.user)
                          .select_related("listing")
                          .order_by("-created_at")[:20])

        return Response(
            {
                "user": {
                    "id": str(request.user.id),
                    "username": getattr(request.user, "username", ""),
                    "email": request.user.email,
                    "first_name": getattr(request.user, "first_name", ""),
                    "is_landlord": getattr(request.user, "is_landlord", False),
                },
                "counts": {
                    "total": total_count,
                    "published": published_count,
                    "unpublished": unpublished_count,
                    "unavailable": unavailable_count,
                    "inquiries": inquiries_qs.count(),
                },
                "properties": RentalHouseSerializer(
                    qs, many=True, context={"request": request}
                ).data,
                "inquiries": ViewingInquirySerializer(
                    inquiries_qs, many=True, context={"request": request}
                ).data,
                "transactions": MpesaTransactionSerializer(
                    transaction_qs, many=True).data,
            }
                 
        )

class ApiListingCreateView(APIView):
    authentication_classes = DEFAULT_AUTH
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get(self, request):
        qs = RentalHouse.objects.select_related("town", "town__county", "neighborhood").order_by(
            "-created_at"
        )

        county = (request.query_params.get("county") or "").strip()
        town = (request.query_params.get("town") or "").strip()
        housing_type = (request.query_params.get("housing_type") or "").strip()
        max_rent = (request.query_params.get("max_rent") or "").strip()
        search = (request.query_params.get("search") or "").strip()

        if county:
            qs = qs.filter(town__county__name__icontains=county)
        if town:
            qs = qs.filter(town__name__icontains=town)
        if housing_type:
            qs = qs.filter(housing_type=housing_type)
        if max_rent:
            try:
                qs = qs.filter(monthly_rent__lte=float(max_rent))
            except ValueError:
                pass
        if search:
            qs = qs.filter(
                Q(title__icontains=search)
                | Q(description__icontains=search)
                | Q(neighborhood__name__icontains=search)
                | Q(nearby_landmark__icontains=search)
            )

        return Response(
            RentalHouseSerializer(
                qs,
                many=True,
                context={"request": request}
            ).data
        )

    def post(self, request):
        serializer = RentalHouseSerializer(
            data=request.data,
            context={"request": request}
        )
        

        if serializer.is_valid():
            serializer.save(
                landlord=request.user,
                is_verified=False,
                status="PENDING",
            )

            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

class ApiListingPhotoUploadView(APIView):
    authentication_classes = DEFAULT_AUTH
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def post(self, request, pk):
        listing = get_object_or_404(RentalHouse, pk=pk, landlord=request.user)

        cover_file = request.FILES.get("cover")
        gallery_files = (
            request.FILES.getlist("photos")
            or request.FILES.getlist("image")
            or []
        )
        video_file = request.FILES.get("video")

        if not cover_file and not gallery_files and not video_file:
            return Response(
                {"detail": "No photo or video file provided."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        created_photos = []
        for f in gallery_files:
            photo_obj = RentalHousePhoto.objects.create(listing=listing, image=f)
            created_photos.append(photo_obj)

        updated_listing = False
        if cover_file:
            listing.image = cover_file
            updated_listing = True
        elif created_photos and not listing.image:
            # Re-open or assign first uploaded photo if no separate cover was sent
            listing.image = created_photos[0].image
            updated_listing = True

        if video_file:
            listing.video = video_file
            updated_listing = True

        if updated_listing:
            listing.save()

        serialized_photos = RentalHousePhotoSerializer(
            created_photos, many=True, context={"request": request}
        ).data

        return Response(
            {
                "listing_id": str(listing.id),
                "uploaded": [f.name for f in gallery_files]
                + ([cover_file.name] if cover_file else []),
                "photos": serialized_photos,
                "image": (
                    request.build_absolute_uri(listing.image.url)
                    if listing.image
                    else None
                ),
                "video": (
                    request.build_absolute_uri(listing.video.url)
                    if listing.video
                    else None
                ),
            },
            status=status.HTTP_201_CREATED,
        )

class ApiLocationsView(APIView):
    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        counties = list(County.objects.values("id", "name").order_by("name"))
        towns = list(Town.objects.values("id", "name", "county_id").order_by("name"))
        neighborhoods = list(
            Neighborhood.objects.values("id", "name", "town_id").order_by("name")
        )
        return Response(
            {
                "counties": counties,
                "towns": towns,
                "neighborhoods": neighborhoods,
            }
        )


class ApiLoginView(APIView):
    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        email = (request.data.get("email") or "").strip()
        username = (request.data.get("username") or "").strip()
        password = request.data.get("password") or ""

        user = None
        if email:
            matched = User.objects.filter(email__iexact=email).first()
            if matched and matched.is_active and matched.check_password(password):
                user = matched

        if user is None and username:
            matched = User.objects.filter(**{User.USERNAME_FIELD: username}).first()
            if matched and matched.is_active and matched.check_password(password):
                user = matched

        if user is None:
            return Response(
                {"detail": "Invalid email or password."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        token, _ = Token.objects.get_or_create(user=user)
        return Response(
            {
                "token": token.key,
                "user": {
                    "id": str(user.id),
                    "username": getattr(user, "username", ""),
                    "email": user.email,
                    "first_name": getattr(user, "first_name", ""),
                    "is_landlord": getattr(user, "is_landlord", False),
                    "is_tenant": getattr(user, "is_tenant", False),
                },
            }
        )
class ProfileAPIView(APIView):
    authentication_classes = DEFAULT_AUTH
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        return Response(
            {
                "id": str(user.id),
                "username": getattr(user, "username", ""),
                "email": user.email,
                "first_name": getattr(user, "first_name", ""),
                "last_name": getattr(user, "last_name", ""),
                "phone_number": getattr(user, "phone_number", "") or "",
                "is_landlord": getattr(user, "is_landlord", False),
                "is_tenant": getattr(user, "is_tenant", False),
            }
        )

    def patch(self, request):
        user = request.user
        for field in ("first_name", "last_name", "email", "phone_number"):
            if field in request.data and hasattr(user, field):
                setattr(user, field, request.data[field])
        user.save()
        return self.get(request)
    
class ChangePasswordAPIView(APIView):
    authentication_classes = DEFAULT_AUTH
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user = request.user

        current_password = request.data.get("current_password", "")
        new_password = request.data.get("new_password", "")
        confirm_password = request.data.get("confirm_password", "")

        if not current_password or not new_password or not confirm_password:
            return Response(
                {"detail": "All password fields are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not user.check_password(current_password):
            return Response(
                {"current_password": ["Current password is incorrect."]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if new_password != confirm_password:
            return Response(
                {"confirm_password": ["New passwords do not match."]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            validate_password(new_password, user=user)
        except ValidationError as exc:
            return Response(
                {"new_password": list(exc.messages)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user.set_password(new_password)
        user.save(update_fields=["password"])

        return Response(
            {"detail": "Password updated successfully."},
            status=status.HTTP_200_OK,
        )

class ListingListCreateAPIView(APIView):
    authentication_classes = DEFAULT_AUTH
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get(self, request):
        qs = (
    RentalHouse.objects.filter(
        status="ACTIVE"
    )
    .select_related("town", "town__county", "neighborhood")
    .prefetch_related("photos")
    .order_by("-created_at")
)

        q = request.GET.get("q", "").strip()
        county_id = request.GET.get("county", "").strip()
        town_id = request.GET.get("town", "").strip()
        neighborhood_id = request.GET.get("neighborhood", "").strip()
        housing_type = request.GET.get("housing_type", "").strip()
        max_rent = request.GET.get("max_rent", "").strip()

        if q:
            qs = qs.filter(
                Q(title__icontains=q)
                | Q(description__icontains=q)
                | Q(town__name__icontains=q)
                | Q(neighborhood__name__icontains=q)
            )
        if county_id:
            qs = qs.filter(town__county_id=county_id)
        if town_id:
            qs = qs.filter(town_id=town_id)
        if neighborhood_id:
            qs = qs.filter(neighborhood_id=neighborhood_id)
        if housing_type:
            qs = qs.filter(housing_type=housing_type)
        if max_rent:
            try:
                qs = qs.filter(monthly_rent__lte=float(max_rent))
            except ValueError:
                pass

        return Response(
            RentalHouseSerializer(qs, many=True, context={"request": request}).data
        )

    
    def post(self, request):
        serializer = RentalHouseSerializer(
            data=request.data,
            context={"request": request}
    )
        print("CONTACT PHONE RECEIVED:", request.data.get("contact_phone"))
        print("ALL RECEIVED PHONE FIELDS:", {
            key: value for key, value in request.data.items()
            if "phone" in key.lower()
})

        if serializer.is_valid():
            serializer.save(
                landlord=request.user,
                is_verified=False,
                status="PENDING",
                is_published=False,
                is_taken=False,
        )

            return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
    )

class ListingDetailAPIView(APIView):
    authentication_classes = DEFAULT_AUTH
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_object(self, pk):
        return get_object_or_404(
            RentalHouse.objects.select_related("town", "town__county", "neighborhood"),
            pk=pk,
        )
    def get(self, request, pk):
        listing = self.get_object(pk)

        is_owner = listing.landlord == request.user
        is_staff = request.user.is_authenticated and request.user.is_staff

        if (
            not is_owner
            and not is_staff
            and listing.status !="ACTIVE"
        
    ):
            return Response(
                {"detail": "Listing not found."},
                status=status.HTTP_404_NOT_FOUND,
        )

        return Response(
        RentalHouseSerializer(listing, context={"request": request}).data
    )

    def put(self, request, pk):
        listing = self.get_object(pk)
        if listing.landlord != request.user and not request.user.is_staff:
            return Response(
                {"detail": "You do not have permission to edit this listing."},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = RentalHouseSerializer(
            listing, data=request.data, context={"request": request}
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, pk):
        listing = self.get_object(pk)
        if listing.landlord != request.user and not request.user.is_staff:
            return Response(
                {"detail": "You do not have permission to edit this listing."},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = RentalHouseSerializer(
            listing, data=request.data, partial=True, context={"request": request}
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        listing = self.get_object(pk)
        if listing.landlord != request.user and not request.user.is_staff:
            return Response(
                {"detail": "You do not have permission to delete this listing."},
                status=status.HTTP_403_FORBIDDEN,
            )
        listing.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
class ApiListingInquiryCreateView(APIView):
    authentication_classes = DEFAULT_AUTH
    permission_classes = [permissions.AllowAny]

    def post(self, request, pk):
        listing = get_object_or_404(RentalHouse, pk=pk)
        serializer = ViewingInquirySerializer(data=request.data)
        if serializer.is_valid():
            tenant = request.user if request.user and request.user.is_authenticated else None
            serializer.save(listing=listing, tenant=tenant)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
class ApiInquiryStatusUpdateView(APIView):
    authentication_classes = DEFAULT_AUTH
    permission_classes = [permissions.IsAuthenticated]

    def patch(self, request, pk):
        inquiry = get_object_or_404(
            ViewingInquiry, pk=pk, listing__landlord=request.user
        )
        new_status = (request.data.get("status") or "").strip()
        valid_statuses = {choice[0] for choice in ViewingInquiry.STATUS_CHOICES}
        if new_status not in valid_statuses:
            return Response(
                {"detail": f"Invalid status. Choose from: {', '.join(sorted(valid_statuses))}"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        inquiry.status = new_status
        inquiry.save(update_fields=["status"])
        return Response(ViewingInquirySerializer(inquiry).data)
    import base64
import re
import requests
from django.conf import settings
from django.db import IntegrityError, transaction
from django.utils import timezone

from .models import MpesaTransaction
from .serializers import MpesaTransactionSerializer
from .utils import format_phone_number
from .views import (
    LISTING_VERIFICATION_FEE,
    expire_stale_pending_payments,
    get_daraja_access_token,
    get_mpesa_configuration_error,
)


class ApiMpesaStkPushView(APIView):
    authentication_classes = DEFAULT_AUTH
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        house = get_object_or_404(RentalHouse, pk=pk, landlord=request.user)
        raw_phone = (request.data.get("phone_number") or "").strip()
        phone_number = format_phone_number(raw_phone)

        if not re.fullmatch(r"254[17]\d{8}", phone_number):
            return Response(
                {"detail": "Enter a valid Kenyan M-Pesa number (e.g. 0712345678 or 254712345678)."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        configuration_error = get_mpesa_configuration_error()
        if configuration_error:
            return Response(
                {"detail": configuration_error},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        with transaction.atomic():
            locked_house = RentalHouse.objects.select_for_update().get(pk=house.pk)
            if locked_house.is_verified:
                return Response(
                    {"detail": "This listing is already verified and published."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            expire_stale_pending_payments(locked_house)

            active_pending = MpesaTransaction.objects.filter(
                listing=locked_house,
                status="pending",
                checkout_request_id__isnull=False,
            ).first()
            if active_pending:
                return Response(
                    {
                        "detail": "An M-Pesa prompt is already active. Enter your PIN within 90 seconds.",
                        "transaction": MpesaTransactionSerializer(active_pending).data,
                    },
                    status=status.HTTP_200_OK,
                )

        access_token = get_daraja_access_token()
        if not access_token:
            return Response(
                {"detail": "Could not authenticate with Safaricom Daraja API."},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        environment = getattr(settings, "MPESA_ENVIRONMENT", "sandbox").lower()
        host = "api.safaricom.co.ke" if environment == "production" else "sandbox.safaricom.co.ke"
        stk_url = f"https://{host}/mpesa/stkpush/v1/processrequest"
        timestamp = timezone.localtime(timezone.now()).strftime("%Y%m%d%H%M%S")
        shortcode = str(getattr(settings, "MPESA_SHORTCODE", "")).strip()
        passkey = str(getattr(settings, "MPESA_PASSKEY", "")).strip()
        callback_url = str(getattr(settings, "MPESA_CALLBACK_URL", "")).strip()

        encoded_password = base64.b64encode(
            f"{shortcode}{passkey}{timestamp}".encode("utf-8")
        ).decode("utf-8")

        payload = {
            "BusinessShortCode": shortcode,
            "Password": encoded_password,
            "Timestamp": timestamp,
            "TransactionType": "CustomerPayBillOnline",
            "Amount": LISTING_VERIFICATION_FEE,
            "PartyA": phone_number,
            "PartyB": shortcode,
            "PhoneNumber": phone_number,
            "CallBackURL": callback_url,
            "AccountReference": f"House_{str(house.id)[:6]}",
            "TransactionDesc": "Listing Verification Fee",
        }

        try:
            res = requests.post(
                stk_url,
                json=payload,
                headers={
                    "Authorization": f"Bearer {access_token}",
                    "Content-Type": "application/json",
                },
                timeout=15,
            )
            res.raise_for_status()
            data = res.json()
        except requests.HTTPError as error:
            err_json = {}
            if error.response is not None:
                try:
                    err_json = error.response.json()
                except ValueError:
                    pass
            msg = (
                err_json.get("errorMessage")
                or err_json.get("ResponseDescription")
                or "M-Pesa rejected the STK Push request."
            )
            return Response({"detail": msg}, status=status.HTTP_502_BAD_GATEWAY)
        except requests.RequestException:
            return Response(
                {"detail": "Could not reach M-Pesa servers. Check your internet connection."},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        if str(data.get("ResponseCode")) != "0" or not data.get("CheckoutRequestID"):
            return Response(
                {
                    "detail": data.get("errorMessage")
                    or data.get("ResponseDescription")
                    or "M-Pesa STK Push failed."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            with transaction.atomic():
                locked_house = RentalHouse.objects.select_for_update().get(pk=house.pk)
                tx = MpesaTransaction.objects.create(
                    listing=locked_house,
                    phone_number=phone_number,
                    amount=LISTING_VERIFICATION_FEE,
                    checkout_request_id=data["CheckoutRequestID"],
                    merchant_request_id=data.get("MerchantRequestID"),
                    status="pending",
                    result_desc=data.get(
                        "ResponseDescription",
                        "STK prompt sent; enter PIN within 90 seconds.",
                    ),
                )
        except IntegrityError:
            return Response(
                {"detail": "Duplicate checkout request received. Please retry."},
                status=status.HTTP_409_CONFLICT,
            )

        return Response(
            {
                "detail": f"STK Push sent to {phone_number}. Enter your M-Pesa PIN to complete verification.",
                "transaction": MpesaTransactionSerializer(tx).data,
            },
            status=status.HTTP_201_CREATED,
        )


class ApiMpesaTransactionStatusView(APIView):
    authentication_classes = DEFAULT_AUTH
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        tx = get_object_or_404(
            MpesaTransaction.objects.select_related("listing"),
            pk=pk,
            listing__landlord=request.user,
        )
        expire_stale_pending_payments(tx.listing)
        tx.refresh_from_db()
        return Response(MpesaTransactionSerializer(tx).data)