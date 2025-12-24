from django.contrib import admin
from .models import Document

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ('title', 'date_original', 'created_at')
    list_filter = ('date_original',)
    search_fields = ('title', 'description')
