from unittest.mock import patch

from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import TestCase

from .models import Document, DocumentChunk
from .retrieval import retrieve


def make_vector(first):
    return [first] + [0.0] * 767


def make_doc_with_chunk(owner, title, vector):
    doc = Document.objects.create(owner=owner, title=title, status="ready")
    DocumentChunk.objects.create(
        document=doc,
        content=f"chunk of {title}",
        chunk_index=0,
        embedding=vector,
        embedding_model=settings.EMBEDDING_MODEL,
    )
    return doc


class RetrievalIsolationTest(TestCase):
    def setUp(self):
        User = get_user_model()
        # Check accounts/models.py for the fields your user needs.
        self.user_a = User.objects.create_user(username="user_a", email="user_a@cortexai.ma", password="password")
        self.user_b = User.objects.create_user(username="user_b", email="user_b@cortexai.ma", password="password")

        # A's chunk is IDENTICAL to the query vector (distance 0).
        make_doc_with_chunk(self.user_a, "doc A", make_vector(1.0))
        # B's chunk is farther from the query.
        make_doc_with_chunk(self.user_b, "doc B", make_vector(0.0))

    @patch("documents.retrieval.embed_query", return_value=make_vector(1.0))
    def test_user_only_gets_own_chunks(self, _mock):
        # 1: search as user_b with k=5, and assert that
        #         every result belongs to a document owned by user_b.
        results_b = list(retrieve("query", self.user_b, k=5))
        self.assertEqual([r.document.title for r in results_b], ["doc B"])

        # 2: assert that user_b gets exactly 1 result,
        #         even though user_a's chunk is much closer to the query.
        self.assertEqual(len(results_b), 1)

        # 3: search as user_a, and assert that user_a gets only "doc A".
        results_a = list(retrieve("query", self.user_a, k=5))
        self.assertEqual([r.document.title for r in results_a], ["doc A"])