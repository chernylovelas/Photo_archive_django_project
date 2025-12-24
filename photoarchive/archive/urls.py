from django.urls import path
from .views import search_view, document_detail, upload_document, edit_document, delete_document

urlpatterns = [
    path('', search_view, name='search'),
    path('document/<int:pk>/', document_detail, name='document_detail'),
    path('upload/', upload_document, name='upload_document'),
    path('document/<int:pk>/edit/', edit_document, name='edit_document'),
    path('document/<int:pk>/delete/', delete_document, name='delete_document'),
]
