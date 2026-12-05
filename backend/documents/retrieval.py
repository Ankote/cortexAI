from django.conf import settings
from pgvector.django import CosineDistance

from .embeddings import embed_query
from .models import DocumentChunk


def retrieve(query, user, k=5):
    query_vector = embed_query(query)
    
    
    return (
        DocumentChunk.objects
        .filter(
            document__owner=user,
            document__status="ready",
            embedding_model=settings.EMBEDDING_MODEL,
            embedding__isnull=False,
        )
        .annotate(distance=CosineDistance("embedding", query_vector))
        .select_related("document")
        .order_by("distance")[:k]
    )

