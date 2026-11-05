import uuid
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin


class UserManager(BaseUserManager):
    def create_user(self, phone_number, password=None, **extra_fields):
        if not phone_number:
            raise ValueError('The Phone Number field must be set')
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
    phone_number = models.CharField(max_length=15, unique=True)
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
        return self.phone_number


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

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    landlord = models.ForeignKey(User, on_delete=models.CASCADE, related_name='listings')
    town = models.ForeignKey(Town, on_delete=models.SET_NULL, null=True)
    neighborhood = models.ForeignKey(Neighborhood, on_delete=models.SET_NULL, null=True)
    landmark = models.ForeignKey(Landmark, on_delete=models.SET_NULL, null=True, blank=True)
    
    title = models.CharField(max_length=200)
    housing_type = models.CharField(max_length=20, choices=HOUSING_TYPES)
    monthly_rent = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField(blank=True)
    
    contact_phone = models.CharField(max_length=15)
    whatsapp_phone = models.CharField(max_length=15, blank=True)
    
    is_verified = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - KSh {self.monthly_rent}"


class MpesaTransaction(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
    )
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    listing = models.ForeignKey(RentalHouse, on_delete=models.CASCADE, related_name='transactions')
    phone_number = models.CharField(max_length=15)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    checkout_request_id = models.CharField(max_length=100, unique=True)
    merchant_request_id = models.CharField(max_length=100, blank=True, null=True)  # Allow nulls so pending triggers don't collide
    mpesa_receipt_number = models.CharField(max_length=50, blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.phone_number} - KSh {self.amount} ({self.status})"