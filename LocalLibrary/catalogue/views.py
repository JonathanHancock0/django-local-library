import datetime

from django.contrib.auth.decorators import login_required, permission_required

from .models import *

from catalogue.forms import RenewBookForm

from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.db.models import RestrictedError
from django.http import HttpResponseRedirect
from django.shortcuts import render, get_object_or_404
from django.urls import reverse, reverse_lazy
from django.views import generic
from django.views.generic.edit import CreateView, UpdateView, DeleteView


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

@login_required
@permission_required('catalogue.can_mark_returned', raise_exception=True)
def renew_book_librarian(request, pk):
    book_instance = get_object_or_404(BookInstance, pk=pk)

    if request.method == 'POST':
        form = RenewBookForm(request.POST)
        if form.is_valid():
            book_instance.due_back = form.cleaned_data['renewal_date']
            book_instance.save()

        #redirects to borrowed book list after submitting
        return HttpResponseRedirect(reverse('all-borrowed'))

    else:
        default_renewal_date = datetime.date.today() + datetime.timedelta(weeks=3)
        form = RenewBookForm(initial={'renewal_date': default_renewal_date})

        context = {
            'form': form,
            'book_instance': book_instance,
        }

    return render(request, 'catalogue/book_renew_librarian.html', context)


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
    paginate_by = 10

class BookDetailView(generic.DetailView):
    model = Book

class BookCreate(PermissionRequiredMixin, CreateView):
    model = Book
    fields = ['title', 'author', 'summary', 'isbn', 'genre', 'language']
    permission_required = 'catalogue.add_book'

class BookUpdate(PermissionRequiredMixin, UpdateView):
    model = Book
    fields = ['title', 'author', 'summary', 'isbn', 'genre', 'language']
    permission_required = 'catalogue.change_book'

class BookDelete(PermissionRequiredMixin, DeleteView):
    model = Book
    success_url = reverse_lazy('books')
    permission_required = 'catalogue.delete_book'

    def form_valid(self, form):
        try:
            self.object.delete()
            return HttpResponseRedirect(self.success_url)
        except RestrictedError:
            return HttpResponseRedirect(
                reverse("book-delete", kwargs={"pk": self.object.pk})
            )

class AuthorListView(generic.ListView):
    model = Author
    context_object_name = 'author_list'

class AuthorDetailView(generic.DetailView):
    model = Author

class AuthorCreate(PermissionRequiredMixin, CreateView):
    model = Author
    fields = ['first_name', 'last_name', 'date_of_birth', 'date_of_death']
    initial = {'date_of_death': datetime.date(2023, 11, 11)}
    permission_required = 'catalogue.add_author'

class AuthorUpdate(PermissionRequiredMixin, UpdateView):
    model = Author
    # Not recommended (potential security issue if more fields added)
    fields = '__all__'
    permission_required = 'catalogue.change_author'

class AuthorDelete(PermissionRequiredMixin, DeleteView):
    model = Author
    #Normally redirects to a page showing the item, but that isn't possible for Delete
    success_url = reverse_lazy('authors')
    permission_required = 'catalogue.delete_author'

    def form_valid(self, form):
        try:
            self.object.delete()
            return HttpResponseRedirect(self.success_url)
        except RestrictedError:
            return HttpResponseRedirect(
                reverse("author-delete", kwargs={"pk": self.object.pk})
            )