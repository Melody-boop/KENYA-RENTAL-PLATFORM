# listings/forms.py
import re

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm, PasswordResetForm
from .models import County, Neighborhood, RentalHouse, Town

User = get_user_model()


class MultipleImageInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleImageField(forms.ImageField):
    widget = MultipleImageInput

    def clean(self, data, initial=None):
        if not data:
            return []
        files = data if isinstance(data, (list, tuple)) else [data]
        if len(files) > 10:
            raise forms.ValidationError('Upload no more than 10 additional photos.')
        return [super(MultipleImageField, self).clean(file, initial) for file in files]


class RentalHouseForm(forms.ModelForm):
    county = forms.ModelChoiceField(
        queryset=County.objects.all(),
        empty_label='Choose a county',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    amenities = forms.MultipleChoiceField(
        choices=RentalHouse.AMENITY_CHOICES,
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )
    photos = MultipleImageField(
        required=False,
        label='Additional property photos',
        widget=MultipleImageInput(attrs={'class': 'form-control', 'accept': 'image/*', 'multiple': True}),
    )

    class Meta:
        model = RentalHouse
        fields = [
            'county',
            'town',
            'neighborhood',
            'street_building',
            'nearby_landmark',
            'directions',
            'title',
            'housing_type',
            'monthly_rent',
            'description',
            'bedrooms',
            'bathrooms',
            'toilets',
            'furnishing_status',
            'floor_number',
            'size_sqm',
            'parking_available',
            'amenities',
            'security_deposit',
            'availability_option',
            'available_from',
            'minimum_rental_months',
            'rental_requirements',
            'viewing_instructions',
            'contact_phone',
            'whatsapp_phone',
            'image',
            'video',
        ]
        widgets = {
            'town': forms.Select(attrs={'class': 'form-select', 'id': 'id_town'}),
            'neighborhood': forms.Select(attrs={'class': 'form-select', 'id': 'id_neighborhood'}),
            'title': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'e.g. Bright two-bedroom apartment near Westlands',
                }
            ),
            'housing_type': forms.Select(attrs={'class': 'form-select'}),
            'monthly_rent': forms.NumberInput(
                attrs={'class': 'form-control', 'placeholder': 'e.g. 25000', 'min': '0.01', 'step': '0.01'}
            ),
            'description': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 5,
                    'placeholder': 'Describe the rooms, natural light, finishes, access, and what makes this home a good fit.',
                }
            ),
            'street_building': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Building or street name (optional)'}),
            'nearby_landmark': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Near Sarit Centre'}),
            'directions': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Helpful directions for finding the property (optional)'}),
            'bedrooms': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'placeholder': 'Optional'}),
            'bathrooms': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'placeholder': 'Optional'}),
            'toilets': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'placeholder': 'Optional'}),
            'furnishing_status': forms.Select(attrs={'class': 'form-select'}, choices=[('', 'Select if known'), *RentalHouse.FURNISHING_CHOICES]),
            'floor_number': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Optional; ground floor is 0'}),
            'size_sqm': forms.NumberInput(attrs={'class': 'form-control', 'min': '0.01', 'step': '0.01', 'placeholder': 'Optional'}),
            'parking_available': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'security_deposit': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '0.01', 'placeholder': 'Optional'}),
            'availability_option': forms.Select(attrs={'class': 'form-select'}),
            'available_from': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'minimum_rental_months': forms.NumberInput(attrs={'class': 'form-control', 'min': '1', 'placeholder': 'Optional'}),
            'rental_requirements': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Optional requirements, such as references or proof of income'}),
            'viewing_instructions': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Optional preferred viewing times or how to arrange a visit'}),
            'contact_phone': forms.TextInput(
                attrs={'class': 'form-control', 'placeholder': '2547XXXXXXXX'}
            ),
            'whatsapp_phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '2547XXXXXXXX (optional)'}),
            'image': forms.FileInput(
                attrs={'class': 'form-control', 'accept': 'image/*'}
            ),
            'video': forms.FileInput(
                attrs={'class': 'form-control', 'accept': 'video/*'}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        county_id = self.data.get('county') if self.is_bound else None
        if not county_id and self.instance and self.instance.pk and self.instance.town_id:
            county_id = self.instance.town.county_id
            self.initial.setdefault('county', county_id)
        self.fields['town'].queryset = Town.objects.filter(county_id=county_id) if county_id else Town.objects.none()
        town_id = self.data.get('town') if self.is_bound else getattr(self.instance, 'town_id', None)
        self.fields['neighborhood'].queryset = Neighborhood.objects.filter(town_id=town_id) if town_id else Neighborhood.objects.none()

    def clean(self):
        cleaned_data = super().clean()
        county = cleaned_data.get('county')
        town = cleaned_data.get('town')
        neighborhood = cleaned_data.get('neighborhood')
        availability = cleaned_data.get('availability_option')
        available_from = cleaned_data.get('available_from')

        if county and town and town.county_id != county.pk:
            self.add_error('town', 'Choose a town in the selected county.')
        if town and neighborhood and neighborhood.town_id != town.pk:
            self.add_error('neighborhood', 'Choose a neighbourhood in the selected town.')
        if availability == 'FROM_DATE' and not available_from:
            self.add_error('available_from', 'Enter the date the property becomes available.')
        if availability == 'NOW':
            cleaned_data['available_from'] = None
        return cleaned_data


class CustomLoginForm(AuthenticationForm):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control rounded-3'
            field.widget.attrs['placeholder'] = f'Enter {field.label.lower()}'


class LandlordRegistrationForm(forms.ModelForm):
    full_name = forms.CharField(
        widget=forms.TextInput(
            attrs={
                'class': 'form-control bg-light border-0',
                'placeholder': 'Enter your full name',
            }
        )
    )
    email = forms.EmailField(
        widget=forms.EmailInput(
            attrs={
                'class': 'form-control bg-light border-0',
                'placeholder': 'name@example.com',
            }
        )
    )
    phone_number = forms.CharField(
        widget=forms.TextInput(
            attrs={
                'class': 'form-control bg-light border-0',
                'placeholder': '254712345678',
            }
        )
    )
    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                'class': 'form-control bg-light border-0',
                'placeholder': 'Create password',
            }
        )
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                'class': 'form-control bg-light border-0',
                'placeholder': 'Confirm password',
            }
        )
    )
    terms = forms.BooleanField(
        required=True,
        error_messages={
            'required': 'You must accept the Terms of Service & Privacy Policy to register.'
        },
        widget=forms.CheckboxInput(
            attrs={'class': 'form-check-input', 'id': 'termsCheck'}
        ),
    )

    class Meta:
        model = User
        fields = ['phone_number', 'email']

    def clean(self):
        cleaned_data = super().clean()
        pwd = cleaned_data.get('password')
        cpwd = cleaned_data.get('confirm_password')
        if pwd and cpwd and pwd != cpwd:
            raise forms.ValidationError('Passwords do not match.')
        return cleaned_data


class LandlordProfileForm(forms.ModelForm):
    full_name = forms.CharField(
        max_length=61,
        label='Full name',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'autocomplete': 'name',
            'placeholder': 'Your first and last name',
        }),
    )

    class Meta:
        model = User
        fields = ['email', 'phone_number']
        widgets = {
            'email': forms.EmailInput(
                attrs={
                    'class': 'form-control',
                    'autocomplete': 'email',
                    'placeholder': 'you@example.com',
                }
            ),
            'phone_number': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'autocomplete': 'tel',
                    'placeholder': '254712345678',
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['email'].required = True
        self.fields['phone_number'].required = True
        self.fields['full_name'].initial = ' '.join(
            value for value in (self.instance.first_name, self.instance.last_name) if value
        )

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        existing = User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk)
        if existing.exists():
            raise forms.ValidationError('This email address is already associated with another account.')
        return email

    def clean_phone_number(self):
        phone_number = self.cleaned_data['phone_number'].strip()
        if not re.fullmatch(r'254[17]\d{8}', phone_number):
            raise forms.ValidationError('Enter a valid Kenyan number, for example 254712345678.')
        existing = User.objects.filter(phone_number=phone_number).exclude(pk=self.instance.pk)
        if existing.exists():
            raise forms.ValidationError('This phone number is already associated with another account.')
        return phone_number

    def clean_full_name(self):
        full_name = ' '.join(self.cleaned_data['full_name'].split())
        parts = full_name.split(' ', 1)
        if len(parts[0]) > 30 or (len(parts) > 1 and len(parts[1]) > 30):
            raise forms.ValidationError('First and last names must each be 30 characters or fewer.')
        return full_name

    def save(self, commit=True):
        user = super().save(commit=False)
        name_parts = self.cleaned_data['full_name'].split(' ', 1)
        user.first_name = name_parts[0]
        user.last_name = name_parts[1] if len(name_parts) > 1 else ''
        if commit:
            user.save()
        return user


class LandlordPasswordChangeForm(PasswordChangeForm):
    old_password = forms.CharField(
        label='Current password',
        strip=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'autocomplete': 'current-password',
            'placeholder': 'Enter your current password',
        }),
    )
    new_password1 = forms.CharField(
        label='New password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'autocomplete': 'new-password',
            'placeholder': 'Choose a new password',
        }),
        help_text=None,
    )
    new_password2 = forms.CharField(
        label='Confirm new password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'autocomplete': 'new-password',
            'placeholder': 'Enter the new password again',
        }),
    )


class TenantRegistrationForm(forms.Form):
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control', 'autocomplete': 'email'}),
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'autocomplete': 'new-password'}),
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'autocomplete': 'new-password'}),
    )

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account already exists for this email.')
        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')
        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', 'Passwords do not match.')
        return cleaned_data


class TenantPasswordResetForm(PasswordResetForm):
    def get_users(self, email):
        return (user for user in super().get_users(email) if user.is_tenant)
    
from io import BytesIO
from PIL import Image, UnidentifiedImageError
from django import forms

ALLOWED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}
MAX_IMAGE_BYTES = 10 * 1024 * 1024  # 10 MB


def validate_real_image(uploaded_file):
    if not uploaded_file:
        return uploaded_file

    if uploaded_file.size > MAX_IMAGE_BYTES:
        raise forms.ValidationError(f'"{uploaded_file.name}" is larger than the 10 MB limit.')

    try:
        uploaded_file.seek(0)
        with Image.open(uploaded_file) as img:
            img.verify()

        uploaded_file.seek(0)
        with Image.open(uploaded_file) as img:
            fmt = (img.format or "").upper()
            if fmt not in ALLOWED_IMAGE_FORMATS:
                raise forms.ValidationError(
                    f'"{uploaded_file.name}" ({fmt or "unknown"}) is not a supported image type. Use JPG, PNG, or WEBP.'
                )
    except UnidentifiedImageError:
        raise forms.ValidationError(f'"{uploaded_file.name}" is not a valid image file (videos, audio, and documents are not allowed).')
    finally:
        try:
            uploaded_file.seek(0)
        except Exception:
            pass

    return uploaded_file