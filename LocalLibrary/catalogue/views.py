from .models import *
from django.shortcuts import render


def index(request):
    """Home page of site"""
    num_books = Book.objects.count()
    num_genres = Genre.objects.count()
    num_authors = Author.objects.count()
    num_instances = BookInstance.objects.count()
    num_languages = Language.objects.count()

    num_instances_available = BookInstance.objects.filter(status__exact=BookInstance.LoanStatus.AVAILABLE).count()
    num_dune = Book.objects.filter(title__contains='DUNE').count()

    context = {
        'num_books': num_books,
        'num_instances': num_instances,
        'num_instances_available': num_instances_available,
        'num_authors': num_authors,
        'num_dune': num_dune,
    }

    return render(request, 'index.html', context=context)