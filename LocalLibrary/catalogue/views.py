from .models import *

from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.shortcuts import render
from django.views import generic


def index(request):
    """Home page of site"""
    num_books = Book.objects.count()
    num_genres = Genre.objects.count()
    num_authors = Author.objects.count()
    num_instances = BookInstance.objects.count()
    num_languages = Language.objects.count()

    num_instances_available = BookInstance.objects.filter(status__exact=BookInstance.LoanStatus.AVAILABLE).count()
    num_dune = Book.objects.filter(title__contains='DUNE').count()

    num_visits = request.session.get('num_visits', 0)
    num_visits += 1
    request.session['num_visits'] = num_visits
    mod_visits = num_visits % 10

    context = {
        'num_books': num_books,
        'num_instances': num_instances,
        'num_instances_available': num_instances_available,
        'num_authors': num_authors,
        'num_dune': num_dune,
        'num_visits': num_visits,
        'mod_visits': mod_visits,
    }
    return render(request, 'index.html', context=context)

class LoanedBooksByUserListView(LoginRequiredMixin,generic.ListView):
    """Generic class-based view listing books on loan to current user."""
    model = BookInstance
    template_name = 'catalogue/bookinstance_list_borrowed_user.html'
    paginate_by = 10

    def get_queryset(self):
        return (
            BookInstance.objects.filter(borrower=self.request.user)
            .filter(status__exact=BookInstance.LoanStatus.ON_LOAN)
            .order_by('due_back')
        )

class LoanedBooksListView(LoginRequiredMixin, PermissionRequiredMixin, generic.ListView):
    model = BookInstance
    template_name = 'catalogue/bookinstance_list_borrowed.html'
    permission_required = 'catalogue.can_mark_returned'
    paginate_by = 10

    def get_queryset(self):
        return (
            BookInstance.objects.filter(status__exact=BookInstance.LoanStatus.ON_LOAN)
            .order_by('due_back')
        )


class BookListView(generic.ListView):
    model = Book
    context_object_name = 'book_list'
    paginate_by = 3

class BookDetailView(generic.DetailView):
    model = Book

class AuthorListView(generic.ListView):
    model = Author
    context_object_name = 'author_list'

class AuthorDetailView(generic.DetailView):
    model = Author