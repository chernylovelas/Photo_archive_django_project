from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render, get_object_or_404, redirect
from .models import Document
from .forms import SearchForm, DocumentForm


def search_view(request):
    form = SearchForm(request.GET or None)
    results = []

    if form.is_valid():
        qs = Document.objects.all()

        date_from = form.cleaned_data.get('date_from')
        date_to = form.cleaned_data.get('date_to')
        keyword = form.cleaned_data.get('keyword')

        for doc in qs:
            reasons = []

            if date_from and date_to:
                if date_from <= doc.date_original <= date_to:
                    reasons.append("попадает в указанный интервал дат")

            if keyword:
                if keyword.lower() in doc.description.lower():
                    reasons.append(
                        f"содержит ключевое слово «{keyword}»"
                    )

            if reasons:
                results.append({
                    'document': doc,
                    'reasons': reasons
                })

    return render(request, 'archive/search.html', {
        'form': form,
        'results': results
    })

def document_detail(request, pk):
    document = get_object_or_404(Document, pk=pk)

    return render(request, 'archive/detail.html', {
        'document': document
    })

@staff_member_required
def upload_document(request):
    if request.method == 'POST':
        form = DocumentForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('search')
    else:
        form = DocumentForm()

    return render(request, 'archive/upload.html', {'form': form})

@staff_member_required
def edit_document(request, pk):
    document = get_object_or_404(Document, pk=pk)
    if request.method == 'POST':
        form = DocumentForm(request.POST, request.FILES, instance=document)
        if form.is_valid():
            form.save()
            return redirect('document_detail', pk=pk)
    else:
        form = DocumentForm(instance=document)

    return render(request, 'archive/upload.html', {'form': form})

@staff_member_required
def delete_document(request, pk):
    document = get_object_or_404(Document, pk=pk)
    document.delete()
    return redirect('search')