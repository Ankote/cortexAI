from rest_framework import serializers
from .models import Document
import fitz
from django.conf import settings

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
            "error_message"
        ]

        read_only_fields = [
            "id",
            "owner",
            "status",
            "extracted_text",
            "created_at",
            "error_message"
        ]

    def validate_file(self, file):
        if not file.name.lower().endswith(".pdf"):
            raise serializers.ValidationError("Only PDF files are accepted.")
        
        if file.size > settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024:
            raise serializers.ValidationError(f"File size exceeds the maximum limit of {settings.MAX_UPLOAD_SIZE_MB} MB.")
        data = file.read()
        try:
            pdf = fitz.open(stream=data, filetype="pdf")
            if pdf.page_count > settings.MAX_PDF_PAGES:
                pdf.close()
                raise serializers.ValidationError(f"PDF has more than {settings.MAX_PDF_PAGES} pages.")
        except fitz.FileDataError:
            raise serializers.ValidationError("This file is not a valid PDF.")

        file.seek(0)  # IMPORTANT: put the file back at the start
        return file

class SearchRequestSerializer(serializers.Serializer):
    query = serializers.CharField(max_length=500, allow_blank=False)
    k = serializers.IntegerField(default=5, min_value=1, max_value=20)

class AskRequestSerializer(serializers.Serializer):
    question = serializers.CharField(max_length=500, allow_blank=False)
