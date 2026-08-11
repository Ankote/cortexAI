from django.urls import path
from .views import DocumentUploadView, DocumentListView, DocumentRetrieveView, DocumentDeleteView


urlpatterns = [
    path("upload/", DocumentUploadView.as_view(), name="document-upload"),
    path("", DocumentListView.as_view(), name="document-list"),
    path("<int:pk>/", DocumentRetrieveView.as_view(), name="document-retrieve"),
    path("<int:pk>/delete/", DocumentDeleteView.as_view(), name="document-delete"),

]