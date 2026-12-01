from django.db import models
from django.conf import settings
from pgvector.django import VectorField, HnswIndex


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
    error_message = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    def delete(self, *args, **kwargs):
        self.file.delete()  # remove file from storage
        super().delete(*args, **kwargs)


class DocumentChunk(models.Model):
    document = models.ForeignKey(
        Document,
        on_delete=models.CASCADE,
        related_name="chunks"
    )

    content = models.TextField()

    chunk_index = models.PositiveIntegerField()
    embedding = VectorField(dimensions=768, null=True, blank=True)
    embedding_model = models.CharField(max_length=100, blank=True, default="")
    page_start = models.PositiveIntegerField(null=True, blank=True)
    page_end = models.PositiveIntegerField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["chunk_index"]
        constraints = [
                models.UniqueConstraint(
                    fields=["document", "chunk_index"],
                    name="unique_document_chunk"
                )
            ]
        indexes = [
            HnswIndex(
                name="chunk_embedding_hnsw_idx",
                fields=["embedding"],
                m=16,
                ef_construction=64,
                opclasses=["vector_cosine_ops"],
            )
        ]

    def __str__(self):
        return f"{self.document.id} - Chunk {self.chunk_index}"