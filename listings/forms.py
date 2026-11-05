# listings/forms.py
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm
from .models import County, Neighborhood, RentalHouse, Town

User = get_user_model()


class RentalHouseForm(forms.ModelForm):
    county = forms.ModelChoiceField(
        queryset=County.objects.all(),
        empty_label='Select County',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )

    class Meta:
        model = RentalHouse
        fields = [
            'county',
            'town',
            'neighborhood',
            'title',
            'housing_type',
            'monthly_rent',
            'description',
            'contact_phone',
            'whatsapp_phone',
            'image',
            'video',
        ]
        widgets = {
            'town': forms.Select(attrs={'class': 'form-select'}),
            'neighborhood': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'e.g. Spacious 2BR Apartment with Balcony',
                }
            ),
            'housing_type': forms.Select(attrs={'class': 'form-select'}),
            'monthly_rent': forms.NumberInput(
                attrs={'class': 'form-control', 'placeholder': 'e.g. 25000'}
            ),
            'description': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 4,
                    'placeholder': 'Describe amenities, water supply, security, parking, etc.',
                }
            ),
            'contact_phone': forms.TextInput(
                attrs={'class': 'form-control', 'placeholder': '07XXXXXXXX'}
            ),
            'whatsapp_phone': forms.TextInput(
                attrs={'class': 'form-control', 'placeholder': '07XXXXXXXX (Optional)'}
            ),
            'image': forms.FileInput(
                attrs={'class': 'form-control', 'accept': 'image/*'}
            ),
            'video': forms.FileInput(
                attrs={'class': 'form-control', 'accept': 'video/*'}
            ),
        }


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
        fields = ['phone_number']

    def clean(self):
        cleaned_data = super().clean()
        pwd = cleaned_data.get('password')
        cpwd = cleaned_data.get('confirm_password')
        if pwd and cpwd and pwd != cpwd:
            raise forms.ValidationError('Passwords do not match.')
        return cleaned_data


class LandlordProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['phone_number']
        widgets = {
            'phone_number': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': '254712345678',
                }
            ),
        }