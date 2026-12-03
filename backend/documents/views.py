# views.py
from rest_framework import generics, permissions
from .models import Document
from .serializers import DocumentSerializer
from .services import process_document

from rest_framework.response import Response
from rest_framework.views import APIView

from .retrieval import retrieve
from .serializers import SearchRequestSerializer, AskRequestSerializer
from .generation import answer_question
import logging
from .llm import LLMError
from rest_framework.throttling import ScopedRateThrottle

logger = logging.getLogger(__name__)



class DocumentUploadView(generics.CreateAPIView):
    serializer_class = DocumentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        document = serializer.save(owner=self.request.user)
        # Process the document after saving
        process_document(document.id)
        document.refresh_from_db()  # Refresh to get updated status and extracted_text


class DocumentListView(generics.ListAPIView):
    serializer_class = DocumentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Document.objects.filter(
            owner=self.request.user
        )


class DocumentRetrieveView(generics.RetrieveAPIView):
    serializer_class = DocumentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Document.objects.filter(
            owner=self.request.user
        )


class DocumentDeleteView(generics.DestroyAPIView):
    serializer_class = DocumentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Document.objects.filter(
            owner=self.request.user
        )


class SearchView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = SearchRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        query = serializer.validated_data['query']
        k = serializer.validated_data['k']

        chunks = retrieve(query, request.user, k)
        return Response([
            {
                "document_id": chunk.document_id,
                "document_title": chunk.document.title,
                "page": chunk.page_start,
                "distance": round(chunk.distance, 3),
                "content": chunk.content,
            }
            for chunk in chunks
        ])
    
class AskView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = AskRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        question = serializer.validated_data['question']
        result = answer_question(question, request.user)
        return Response(result)

class AskView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "ask"

    def post(self, request):
        serializer = AskRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        question = serializer.validated_data["question"]

        # try to get the answer; if LLMError happens:
        #   log it with logger.exception (user id only, never the question text)
        #   return a Response with {"detail": "The answer service is temporarily unavailable. Please try again."}
        #   and status=503
        try:
            result = answer_question(question, request.user)
            return Response(result)
        except LLMError as e:
            logger.exception(f"LLMError for user {request.user.id}: {str(e)}")
            return Response(
                {"detail": "The answer service is temporarily unavailable. Please try again."},
                status=503
            )
        ...