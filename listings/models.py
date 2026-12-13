import uuid
from decimal import Decimal
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.conf import settings
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin


class UserManager(BaseUserManager):
    def create_user(self, phone_number=None, password=None, **extra_fields):
        email = extra_fields.get('email')
        if not phone_number and not email:
            raise ValueError('A phone number or email address must be set')
        if email:
            extra_fields['email'] = self.normalize_email(email).lower()
        user = self.model(phone_number=phone_number, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone_number, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_landlord', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(phone_number, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    phone_number = models.CharField(max_length=15, unique=True, blank=True, null=True)
    email = models.EmailField(max_length=254, unique=True, blank=True, null=True)
    first_name = models.CharField(max_length=30, blank=True)
    last_name = models.CharField(max_length=30, blank=True)
    is_landlord = models.BooleanField(default=False)
    is_tenant = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)

    objects = UserManager()

    USERNAME_FIELD = 'phone_number'
    REQUIRED_FIELDS = []

    def __str__(self):
        return self.phone_number or self.email or str(self.pk)


class County(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        verbose_name_plural = "Counties"
        ordering = ['name']

    def __str__(self):
        return self.name


class Town(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    county = models.ForeignKey(County, on_delete=models.CASCADE, related_name='towns', null=True, blank=True)
    name = models.CharField(max_length=100)

    class Meta:
        ordering = ['name']
        unique_together = ('county', 'name')

    def __str__(self):
        return f"{self.name} ({self.county.name if self.county else 'N/A'})"


class Neighborhood(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    town = models.ForeignKey(Town, on_delete=models.CASCADE, related_name='neighborhoods')
    name = models.CharField(max_length=100)
    is_approved = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']
        unique_together = ('town', 'name')

    def __str__(self):
        return f"{self.name} - {self.town.name}"


class Landmark(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    neighborhood = models.ForeignKey(Neighborhood, on_delete=models.CASCADE, related_name='landmarks')
    name = models.CharField(max_length=100)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.neighborhood.name})"


class RentalHouse(models.Model):
    image = models.ImageField(upload_to='property_photos/', blank=True, null=True)
    video = models.FileField(
      upload_to='property_videos/',
      blank=True,
      null=True,
      help_text='Upload a video tour (MP4/WebM)',
  )
    HOUSING_TYPES = [
        ('SINGLE', 'Single Room'),
        ('BEDSITTER', 'Bedsitter'),
        ('1BR', '1 Bedroom'),
        ('2BR', '2 Bedroom'),
        ('3BR', '3 Bedroom'),
        ('4BR_PLUS', '4+ Bedroom / Own Compound'),
    ]

    STATUS_CHOICES = [
        ('PENDING', 'Pending Verification'),
        ('ACTIVE', 'Active'),
        ('OCCUPIED', 'Occupied'),
    ]
    FURNISHING_CHOICES = [
        ('UNFURNISHED', 'Unfurnished'),
        ('PART_FURNISHED', 'Part-furnished'),
        ('FURNISHED', 'Furnished'),
    ]
    AVAILABILITY_CHOICES = [
        ('NOW', 'Available now'),
        ('FROM_DATE', 'Available from a date'),
    ]
    AMENITY_CHOICES = [
        ('water', 'Water supply'),
        ('borehole', 'Borehole'),
        ('electricity', 'Electricity'),
        ('internet', 'Internet'),
        ('security_personnel', 'Security personnel'),
        ('cctv', 'CCTV'),
        ('gated_compound', 'Gated compound'),
        ('parking', 'Parking'),
        ('balcony', 'Balcony'),
        ('swimming_pool', 'Swimming pool'),
        ('gym', 'Gym'),
        ('laundry', 'Laundry facilities'),
        ('backup_generator', 'Backup generator'),
        ('lift', 'Lift'),
        ('hot_shower', 'Hot shower'),
        ('built_in_wardrobes', 'Built-in wardrobes'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    landlord = models.ForeignKey(User, on_delete=models.CASCADE, related_name='listings')
    town = models.ForeignKey(Town, on_delete=models.SET_NULL, null=True)
    neighborhood = models.ForeignKey(Neighborhood, on_delete=models.SET_NULL, null=True)
    landmark = models.ForeignKey(Landmark, on_delete=models.SET_NULL, null=True, blank=True)
    
    title = models.CharField(max_length=200)
    housing_type = models.CharField(max_length=20, choices=HOUSING_TYPES)
    monthly_rent = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
    )
    description = models.TextField()
    street_building = models.CharField(max_length=200, blank=True)
    nearby_landmark = models.CharField(max_length=200, blank=True)
    directions = models.TextField(blank=True)
    bedrooms = models.PositiveSmallIntegerField(null=True, blank=True)
    bathrooms = models.PositiveSmallIntegerField(null=True, blank=True)
    toilets = models.PositiveSmallIntegerField(null=True, blank=True)
    furnishing_status = models.CharField(max_length=20, choices=FURNISHING_CHOICES, blank=True)
    floor_number = models.SmallIntegerField(null=True, blank=True)
    size_sqm = models.DecimalField(
        max_digits=9,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal('0.01'))],
    )
    parking_available = models.BooleanField(default=False)
    amenities = models.JSONField(default=list, blank=True)
    security_deposit = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal('0'))],
    )
    availability_option = models.CharField(
        max_length=12,
        choices=AVAILABILITY_CHOICES,
        default='NOW',
    )
    available_from = models.DateField(null=True, blank=True)
    minimum_rental_months = models.PositiveSmallIntegerField(null=True, blank=True)
    rental_requirements = models.TextField(blank=True)
    viewing_instructions = models.TextField(blank=True)
    
    contact_phone = models.CharField(max_length=15)
    whatsapp_phone = models.CharField(max_length=15, blank=True)
    
    is_verified = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_published = models.BooleanField(default=True)
    is_taken = models.BooleanField(default=False)
    class Meta:
        ordering = ['-created_at']

    def clean(self):
        super().clean()
        if self.availability_option == 'FROM_DATE' and not self.available_from:
            raise ValidationError({'available_from': 'Enter the date this property becomes available.'})
        if self.availability_option == 'NOW' and self.available_from:
            self.available_from = None

    @property
    def amenity_labels(self):
        labels = dict(self.AMENITY_CHOICES)
        return [labels[key] for key in self.amenities if key in labels]

    def __str__(self):
        return f"{self.title} - KSh {self.monthly_rent}"


class RentalHousePhoto(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    listing = models.ForeignKey(RentalHouse, on_delete=models.CASCADE, related_name='photos')
    image = models.ImageField(upload_to='property_photos/gallery/')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"Photo for {self.listing.title}"




class MpesaTransaction(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('timeout', 'Timed out'),
        ('failed', 'Failed'),
    )
    VERIFICATION_METHOD_CHOICES = (
        ('stk', 'STK Push'),
        ('manual', 'Manual SMS review'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    listing = models.ForeignKey(RentalHouse, on_delete=models.CASCADE, related_name='transactions')
    checkout_request_id = models.CharField(max_length=100, unique=True, blank=True, null=True)
    merchant_request_id = models.CharField(max_length=100, blank=True, null=True)
    mpesa_receipt_number = models.CharField(max_length=50, blank=True, null=True, unique=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    phone_number = models.CharField(max_length=15)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    result_desc = models.TextField(blank=True, null=True)
    verification_method = models.CharField(
        max_length=10,
        choices=VERIFICATION_METHOD_CHOICES,
        default='stk',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.mpesa_receipt_number or self.checkout_request_id or self.pk} - {self.status}"

class PasswordResetCode(models.Model):
    CHANNEL_EMAIL = "EMAIL"
    CHANNEL_PHONE = "PHONE"

    CHANNEL_CHOICES = [
        (CHANNEL_EMAIL, "Email"),
        (CHANNEL_PHONE, "Phone"),
    ]

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="password_reset_codes",
    )
    channel = models.CharField(max_length=10, choices=CHANNEL_CHOICES)
    destination = models.CharField(max_length=255)
    code = models.CharField(max_length=12)
    token = models.CharField(max_length=64, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

class ViewingInquiry(models.Model):
    STATUS_CHOICES = [
        ("NEW", "New"),
        ("CONTACTED", "Contacted"),
        ("SCHEDULED", "Viewing Scheduled"),
        ("CLOSED", "Closed"),
    ]

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )
    listing = models.ForeignKey(
        "RentalHouse",
        on_delete=models.CASCADE,
        related_name="inquiries",
    )
    tenant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="inquiries",
        blank=True,
        null=True,
    )
    full_name = models.CharField(max_length=150)
    phone_number = models.CharField(max_length=30)
    email = models.EmailField(blank=True)
    preferred_date = models.DateField(blank=True, null=True)
    message = models.TextField(blank=True)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="NEW",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
