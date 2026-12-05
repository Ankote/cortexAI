from types import SimpleNamespace
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase

from .generation import NO_ANSWER
from .llm import LLMError


def fake_chunk(distance):
    document = SimpleNamespace(id=1, title="Ocean report")
    return SimpleNamespace(
        document=document, document_id=1, page_start=3,
        content="The ocean absorbs heat.", distance=distance,
    )


class AskEndpointTest(APITestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            username="ask_user", email="ask@cortexai.ma", password="password"
        )
        self.client.force_authenticate(user)
        self.url = reverse("document-ask")   # check the name in urls.py

    def ask(self, question="What does the ocean absorb?"):
        return self.client.post(self.url, {"question": question}, format="json")

    @patch("documents.generation.call_llm", return_value="It absorbs heat [1].")
    @patch("documents.generation.retrieve")
    def test_close_chunk_gives_answer_and_sources(self, mock_retrieve, mock_llm):
        mock_retrieve.return_value = [fake_chunk(distance=0.2)]
        response = self.ask()
        self.assertEqual(response.status_code, 200, response.data)
    @patch("documents.generation.call_llm")
    @patch("documents.generation.retrieve")
    def test_far_chunk_is_refused_without_calling_llm(self, mock_retrieve, mock_llm):
        mock_retrieve.return_value = [fake_chunk(distance=0.9)]
        response = self.ask("Who won the World Cup?")

    @patch("documents.generation.call_llm", side_effect=LLMError("down"))
    @patch("documents.generation.retrieve")
    def test_llm_failure_gives_503(self, mock_retrieve, mock_llm):
        mock_retrieve.return_value = [fake_chunk(distance=0.2)]

    def test_empty_question_gives_400(self):
        ...

    def test_ask_requires_login(self):
        self.client.force_authenticate(user=None)
        ...