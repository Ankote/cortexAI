from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.urls import reverse
from django.conf import settings
from .models import User 
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.contrib.auth.tokens import default_token_generator
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ("email", "username", "password")

    def create(self, validated_data):
        user = User.objects.create_user(
            email=validated_data["email"],
            username=validated_data["username"],
            password=validated_data["password"],
        )

        user.is_active = False
        user.save()

        self.send_verification_email(user)

        return user

    def send_verification_email(self, user):
       
        token = default_token_generator.make_token(user)

        verification_url = f"http://localhost:8000/api/accounts/verify/{user.id}/{token}/"

        context = {
            "user": user,
            "verification_url": verification_url,
        }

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
        data = super().validate(attrs)

        if not self.user.is_active:
            raise serializers.ValidationError(
                {"error": "Account not verified. Please check your email."}
            )

        return data