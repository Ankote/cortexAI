
from django.db import models
from django.conf import settings


class Document(models.Model):

    STATUS_CHOICES = (
        ("uploaded", "Uploaded"),
        ("processing", "Processing"),
        ("ready", "Ready"),
        ("failed", "Failed"),
    )

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="documents"
    )
    EXTRACTION_TYPE_CHOICES = (
    ("digital", "Digital"),
    ("ocr", "OCR"),
    ("hybrid", "Hybrid"),
    )

    extraction_type = models.CharField(
        max_length=10,
        choices=EXTRACTION_TYPE_CHOICES,
        blank=True,
        null=True
    )

    title = models.CharField(max_length=255)
    file = models.FileField(upload_to="documents/uploads/")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="uploaded")
    extracted_text = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    def delete(self, *args, **kwargs):
        self.file.delete()  # remove file from storage
        super().delete(*args, **kwargs)