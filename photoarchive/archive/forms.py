from django import forms
from .models import Document

class SearchForm(forms.Form):
    date_from = forms.DateField(
        required=False,
        label="Дата с",
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    date_to = forms.DateField(
        required=False,
        label="Дата по",
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    keyword = forms.CharField(
        required=False,
        label="Ключевое слово"
    )

class DocumentForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = ['title', 'description', 'date_original', 'file', 'preview']