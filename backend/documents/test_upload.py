import tempfile
from unittest.mock import patch

import fitz
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse
from rest_framework.test import APITestCase

def make_pdf_bytes(pages=3):
    """Build a small valid PDF in memory."""
    pdf = fitz.open()
    for _ in range(pages):
        pdf.new_page()
    data = pdf.tobytes()
    pdf.close()
    return data


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
@patch("documents.views.process_document_task")
class UploadValidationTest(APITestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            username="upload_user", email="upload@cortexai.ma", password="password"
        )
        self.client.force_authenticate(user)
        self.url = reverse("document-upload")

    def upload(self, name, content):
        file = SimpleUploadedFile(name, content, content_type="application/pdf")
        return self.client.post(self.url, {"title": "test", "file": file}, format="multipart")
    def test_valid_pdf_is_accepted(self, mock_task):
        with self.captureOnCommitCallbacks(execute=True):
            response = self.upload("ok.pdf", make_pdf_bytes(pages=1))
        self.assertEqual(response.status_code, 201, response.data)
        mock_task.delay.assert_called_once()           # processing was queued                  
    @override_settings(MAX_PDF_PAGES=2)
    def test_too_many_pages_is_rejected(self, mock_process):
        response = self.upload("big.pdf", make_pdf_bytes(pages=3))
        self.assertEqual(response.status_code, 400)
        self.assertIn("file", response.data)
        mock_process.assert_not_called()


    def test_text_renamed_to_pdf_is_rejected(self, mock_process):
        response = self.upload("fake.pdf", b"hello")
        self.assertEqual(response.status_code, 400)
        self.assertIn("file", response.data)        # the error is about the file field
        mock_process.assert_not_called()            # processing never started

    def test_wrong_extension_is_rejected(self, _mock):
        response = self.upload("note.txt", make_pdf_bytes())
        self.assertEqual(response.status_code, 400)
    
    def test_upload_requires_login(self, _mock):
        self.client.force_authenticate(user=None)
        response = self.upload("ok.pdf", make_pdf_bytes())
        self.assertEqual(response.status_code, 401)
        