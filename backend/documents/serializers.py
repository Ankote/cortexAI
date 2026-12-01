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
    

# serializers.py
class SearchRequestSerializer(serializers.Serializer):
    query = serializers.CharField(max_length=500, allow_blank=False)
    k = serializers.IntegerField(default=5, min_value=1, max_value=20)

class AskRequestSerializer(serializers.Serializer):
    question = serializers.CharField(max_length=500, allow_blank=False)
