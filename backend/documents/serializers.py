from rest_framework import serializers

from .models import Document


class DocumentSerializer(serializers.ModelSerializer):

    class Meta:
        model = Document
        fields = [
            "id",
            "title",
            "file",
            "status",
            "extracted_text",
            "created_at",
            "owner",
        ]

        read_only_fields = [
            "id",
            "owner",
            "status",
            "extracted_text",
            "created_at",
        ]