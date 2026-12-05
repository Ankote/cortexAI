from django.urls import path
from .views import RegisterView, VerifyEmailView, MeView

urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
     path("verify/<int:user_id>/<str:token>/", VerifyEmailView.as_view(), name="verify-email"),
     path("me/", MeView.as_view(), name="me"),
]