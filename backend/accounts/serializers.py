import logging

from django.conf import settings
from django.contrib.auth.password_validation import validate_password as run_validators
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import EmailMultiAlternatives
from django.db import transaction
from django.template.loader import render_to_string
from rest_framework import serializers
from rest_framework.exceptions import APIException, AuthenticationFailed
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import User


logger = logging.getLogger(__name__)


class EmailSendError(APIException):
    status_code = 503
    default_detail = "We could not send the verification email. Please try again."

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ("email", "username", "first_name", "last_name", "password")
        extra_kwargs = {
            "first_name": {"required": True, "allow_blank": False},
            "last_name": {"required": True, "allow_blank": False},
        }
        
class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ("email", "username", "first_name", "last_name", "password")
        extra_kwargs = {
            "first_name": {"required": True, "allow_blank": False},
            "last_name": {"required": True, "allow_blank": False},
        }

    def validate_password(self, value):
        run_validators(value)
        return value

    def create(self, validated_data):
        with transaction.atomic():
            user = User.objects.create_user(**validated_data, is_active=False)
            try:
                self.send_verification_email(user)
            except Exception:
                logger.exception("Could not send verification email")
                raise EmailSendError()  # leaving the block rolls back the new user
        return user

    def send_verification_email(self, user):
        token = default_token_generator.make_token(user)
        verification_url = f"{settings.FRONTEND_URL}/verify/{user.id}/{token}"

        context = {"user": user, "verification_url": verification_url}
        html_content = render_to_string("emails/verify_email.html", context)
        text_content = f"Verify your account: {verification_url}"

        email = EmailMultiAlternatives(
            subject="Verify your account",
            body=text_content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[user.email],
        )
        email.attach_alternative(html_content, "text/html")
        email.send()


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        email = attrs.get(self.username_field)
        user = User.objects.filter(email__iexact=email).first()
        # Say "not verified" only after the password is correct,
        # so strangers cannot learn which emails have accounts.
        if user and not user.is_active and user.check_password(attrs.get("password")):
            raise AuthenticationFailed("Account not verified. Please check your email.")
        return super().validate(attrs)
    
class MeSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "email", "username", "first_name", "last_name")