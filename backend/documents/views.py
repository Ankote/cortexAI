from django.shortcuts import render
from rest_framework import generics, permissions
from .models import Document
from .serializers import DocumentSerializer

from .utils import extract_text_from_pdf


class DocumentUploadView(generics.CreateAPIView):
    serializer_class = DocumentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        document = serializer.save(owner=self.request.user)

        document.status = "processing"
        document.save()

        try:
            text = extract_text_from_pdf(document.file.path)

            document.extracted_text = text
            document.status = "ready"

        except Exception as e:
            document.status = "failed"

        document.save()


class DocumentListView(generics.ListAPIView):
    serializer_class = DocumentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Document.objects.filter(owner=self.request.user)

class DocumentRetrieveView(generics.RetrieveAPIView):

    serializer_class = DocumentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Document.objects.filter(owner=self.request.user)


class DocumentDeleteView(generics.DestroyAPIView):

    serializer_class = DocumentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Document.objects.filter(owner=self.request.user)

