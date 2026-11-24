from django.contrib import admin
from django.contrib.auth import get_user_model
from .models import County, Town, Neighborhood, RentalHouse, MpesaTransaction

User = get_user_model()

@admin.register(County)
class CountyAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(Town)
class TownAdmin(admin.ModelAdmin):
    list_display = ('name', 'county')
    list_filter = ('county',)
    search_fields = ('name', 'county__name')

@admin.register(Neighborhood)
class NeighborhoodAdmin(admin.ModelAdmin):
    list_display = ('name', 'town')
    list_filter = ('town__county', 'town')
    search_fields = ('name', 'town__name')

@admin.register(RentalHouse)
class RentalHouseAdmin(admin.ModelAdmin):
    list_display = ['title', 'landlord', 'town', 'monthly_rent', 'is_verified', 'created_at']
    list_filter = ('is_verified', 'housing_type', 'town__county', 'town')
    search_fields = ('title', 'description', 'contact_phone')
    list_editable = ('is_verified',)

    # Organizes fields explicitly in the Django Admin edit form
    fields = (
        'landlord',
        'title',
        'housing_type',
        'monthly_rent',
        'description',
        'image',
        'video',  # Explicitly listed here for file uploads
        'town',
        'neighborhood',
        'landmark',
        'contact_phone',
        'whatsapp_phone',
        'is_verified',
        'status',
    )


@admin.register(MpesaTransaction)
class MpesaTransactionAdmin(admin.ModelAdmin):
    list_display = (
        'phone_number',
        'amount',
        'mpesa_receipt_number',
        
        'status',
        'created_at',
    )
    list_filter = ('status', )
    search_fields = ('phone_number', 'checkout_request_id', 'mpesa_receipt_number')
    actions = ('approve_manual_receipts',)

    @admin.action(description='Approve selected manual M-PESA receipts')
    def approve_manual_receipts(self, request, queryset):
        approved = 0
        for payment in queryset.filter(
            verification_method='manual',
            status='pending',
            mpesa_receipt_number__isnull=False,
        ).select_related('listing'):
            payment.status = 'completed'
            payment.result_desc = 'Manual receipt verified by an administrator.'
            payment.save(update_fields=['status', 'result_desc'])
            RentalHouse.objects.filter(pk=payment.listing_id).update(
                is_verified=True,
                status='ACTIVE',
            )
            approved += 1
        self.message_user(request, f'{approved} manual receipt(s) approved and listing(s) verified.')


# Unregister default User if already registered, then register safely
if admin.site.is_registered(User):
    admin.site.unregister(User)

@admin.register(User)
class CustomUserAdmin(admin.ModelAdmin):
    def get_list_display(self, request):
        model_fields = [f.name for f in self.model._meta.get_fields()]
        display_fields = ['id']
        for field in ['phone_number', 'username', 'email', 'is_staff', 'is_active']:
            if field in model_fields:
                display_fields.append(field)
        return display_fields