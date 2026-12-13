from .models import MpesaTransaction, RentalHouse, RentalHousePhoto, User

from rest_framework import serializers
class MpesaTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = MpesaTransaction
        fields = [
            "id",
            "listing",
            "checkout_request_id",
            "merchant_request_id",
            "mpesa_receipt_number",
            "amount",
            "phone_number",
            "status",
            "result_desc",
            "verification_method",
            "created_at",
        ]
        read_only_fields = fields
from rest_framework import serializers
from .models import RentalHouse, RentalHousePhoto, User


class RentalHousePhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = RentalHousePhoto
        fields = ['id', 'image', 'created_at']
        read_only_fields = ['id', 'created_at']


class RentalHouseSerializer(serializers.ModelSerializer):
    photos = RentalHousePhotoSerializer(many=True, read_only=True)
    landlord_name = serializers.CharField(source='landlord.get_full_name', read_only=True)
    landlord_phone = serializers.CharField(source='landlord.phone_number', read_only=True)
    county_name = serializers.CharField(source='town.county.name', read_only=True, allow_null=True)
    town_name = serializers.CharField(source='town.name', read_only=True, allow_null=True)
    neighborhood_name = serializers.CharField(
        source='neighborhood.name', read_only=True, allow_null=True
    )

    class Meta:
        model = RentalHouse
        fields = '__all__'
        read_only_fields = [
            'id',
            'landlord',
            'is_verified',
            'status',
            'created_at',
]


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'id',
            'first_name',
            'last_name',
            'email',
            'phone_number',
            'is_landlord',
            'is_tenant',
        ]
        read_only_fields = ['id', 'is_landlord', 'is_tenant']
from .models import RentalHouse, RentalHousePhoto, User, ViewingInquiry


class ViewingInquirySerializer(serializers.ModelSerializer):
    listing_title = serializers.CharField(source="listing.title", read_only=True)

    class Meta:
        model = ViewingInquiry
        fields = [
            "id",
            "listing",
            "listing_title",
            "full_name",
            "phone_number",
            "email",
            "preferred_date",
            "message",
            "status",
            "created_at",
        ]
        read_only_fields = ["id", "listing", "listing_title", "status", "created_at"]