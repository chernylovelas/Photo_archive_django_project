import io
import os

import pytest
from unittest.mock import patch
from django.urls import reverse
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client
from PIL import Image
from reportlab.pdfgen import canvas

from archive.models import Document


# Функции для генерации тестовых файлов
def get_test_image_file():
    img_io = io.BytesIO()
    image = Image.new('RGB', (100, 100), color='blue')
    image.save(img_io, 'JPEG')
    img_io.seek(0)
    return SimpleUploadedFile("test.jpg", img_io.read(), content_type="image/jpeg")


def get_test_pdf_file():
    pdf_io = io.BytesIO()
    c = canvas.Canvas(pdf_io)
    c.drawString(100, 750, "Hello PDF")
    c.showPage()
    c.save()
    pdf_io.seek(0)
    return SimpleUploadedFile("test.pdf", pdf_io.read(), content_type="application/pdf")


@pytest.mark.django_db
class TestPhotoArchive:

    def setup_method(self):
        self.user = User.objects.create_user(username='user', password='pass')
        self.admin = User.objects.create_superuser(username='admin', password='pass')
        self.client = Client()

    def test_create_image_document(self):
        img = get_test_image_file()
        doc = Document.objects.create(
            title="ImageDoc",
            description="Test image",
            date_original="2025-12-24",
            file=img
        )
        assert doc.id is not None
        assert doc.title == "ImageDoc"

    def test_create_pdf_document(self):
        pdf = get_test_pdf_file()
        with patch("archive.models.convert_from_path") as mock_convert:
            mock_convert.return_value = []  # мокаем генерацию превью
            doc = Document.objects.create(
                title="PDFDoc",
                description="Test PDF",
                date_original="2025-12-24",
                file=pdf
            )
        assert doc.id is not None
        assert doc.title == "PDFDoc"

    def test_preview_generated(self):
        img = get_test_image_file()
        with patch("archive.models.convert_from_path") as mock_convert:
            mock_convert.return_value = []
            doc = Document.objects.create(
                title="PreviewDoc",
                description="Preview",
                date_original="2025-12-24",
                file=img
            )
        doc.save()
        assert doc.preview is not None

    def test_search_keyword(self):
        Document.objects.create(
            title="Doc1",
            description="keyword match",
            date_original="2025-01-01",
            file=get_test_image_file()
        )
        response = self.client.get(reverse('search'), {'keyword': 'keyword'})
        assert response.status_code == 200
        assert b"keyword match" in response.content

    def test_search_date_range(self):
        Document.objects.create(
            title="Doc2",
            description="date test",
            date_original="2025-06-01",
            file=get_test_image_file()
        )
        response = self.client.get(reverse('search'), {'date_from': '2025-05-01', 'date_to': '2025-06-30'})
        assert response.status_code == 200
        assert b"date test" in response.content

    def test_document_detail_view(self):
        doc = Document.objects.create(
            title="DetailDoc",
            description="Detail",
            date_original="2025-12-24",
            file=get_test_image_file()
        )
        response = self.client.get(reverse('document_detail', args=[doc.id]))
        assert response.status_code == 200
        assert b"DetailDoc" in response.content

    def test_document_download(self):
        doc = Document.objects.create(
            title="DownloadDoc",
            description="Download",
            date_original="2025-12-24",
            file=get_test_image_file()
        )
        assert os.path.exists(doc.file.path)

    def test_admin_access_required_for_upload(self):
        self.client.login(username='user', password='pass')
        response = self.client.get(reverse('upload_document'))
        assert response.status_code == 302  # редирект на логин
        self.client.login(username='admin', password='pass')
        response = self.client.get(reverse('upload_document'))
        assert response.status_code == 200

    def test_broken_pdf_handling(self):
        pdf = SimpleUploadedFile("broken.pdf", b"not a pdf", content_type="application/pdf")
        with patch("archive.models.convert_from_path") as mock_convert:
            mock_convert.side_effect = Exception("Broken PDF")
            doc = Document.objects.create(
                title="BrokenPDF",
                description="Broken",
                date_original="2025-12-24",
                file=pdf
            )
        assert doc.id is not None

    def test_admin_can_edit_document(self):
        self.client.login(username='admin', password='pass')
        doc = Document.objects.create(
            title="EditDoc",
            description="Before",
            date_original="2025-12-24",
            file=get_test_image_file()
        )
        url = reverse('edit_document', args=[doc.id])
        response = self.client.post(url, {
            'title': 'EditedDoc',
            'description': 'After',
            'date_original': '2025-12-24',
            'file': doc.file,
        })
        doc.refresh_from_db()
        assert response.status_code in [200, 302]
        assert doc.title == 'EditedDoc'
        assert doc.description == 'After'
