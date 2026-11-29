import logging

from django.db import transaction
from django.conf import settings
from .chunking import chunk_pages
from .extraction import extract_pages, get_extraction_type
from .models import Document, DocumentChunk
from .embeddings import embed_documents

logger = logging.getLogger(__name__)


def process_document(document_id):
    document = Document.objects.get(id=document_id)
    document.status = "processing"
    document.save(update_fields=["status"])
    try:
        pages = extract_pages(document.file.path)
        chunks = chunk_pages(pages)
        if not chunks:
            raise ValueError("No chunks were created from the document pages.")
        # 1: if there are no chunks, raise ValueError with a clear message
        if not pages:
            raise ValueError("No pages were extracted from the document.")
        # 2: make the list of texts from `chunks`, and call embed_documents
        text_list = [chunk["content"] for chunk in chunks]
        vectors = embed_documents(text_list)

        
        with transaction.atomic(): # we use transaction.atomic() to ensure that either all changes are saved or none are saved in case of an error
            # 1: delete the old chunks of this document
            document.chunks.all().delete()
            # 2: create the new chunks with bulk_create
            DocumentChunk.objects.bulk_create([
                DocumentChunk(
                    document=document,
                    content=chunk["content"],
                    chunk_index=chunk["chunk_index"],
                    page_start=chunk["page_start"],
                    page_end=chunk["page_end"],
                    embedding=vectors[i],
                    embedding_model=settings.EMBEDDING_MODEL
                ) for i, chunk in enumerate(chunks)
            ])

            document.extraction_type = get_extraction_type(pages)
            document.extracted_text = "\n\n".join(page["text"] for page in pages)
            document.error_message = ""
            document.status = "ready"
            document.save(update_fields=[
                "extraction_type", "extracted_text", "status", "error_message",
            ])

        logger.info("Document %s processed successfully", document_id)
    except Exception as e:
        document.status = "failed"
        document.error_message = str(e)[:500]
        logger.exception("Failed to process document %s", document_id)
        document.save(update_fields=["status", "error_message"])



