import uuid
from django.contrib.auth import get_user_model
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter


class CustomSocialAccountAdapter(DefaultSocialAccountAdapter):
    def populate_user(self, request, sociallogin, data):
        user = super().populate_user(request, sociallogin, data)
        if not getattr(user, 'phone_number', None):
            user_model = get_user_model()
            while True:
                phone_number = f"254{uuid.uuid4().int % 1_000_000_000:09d}"
                if not user_model.objects.filter(phone_number=phone_number).exists():
                    user.phone_number = phone_number
                    break
        user.is_tenant = True
        return user