from django.urls import path, re_path
from . import views

#Regex ensures that there are one or more digits after book/, and sends them to parameter pk
#All books released on a particular data could be localhost/books/year/month/day
#re_path(r'^books/(?P<year>\d+)/(?P<month>\d+)/(?P<day>\d+)')

urlpatterns = [
    path('', views.index, name='index'),
    path('books/', views.BookListView.as_view(), name='books'),
    re_path(r'^book/(?P<pk>\d+)$', views.BookDetailView.as_view(), name='book-detail'),
    path('authors', views.AuthorListView.as_view(), name='authors' ),
    re_path(r'author/(?P<pk>\d+)$', views.AuthorDetailView.as_view(), name='author-detail'),
    path('mybooks/', views.LoanedBooksByUserListView.as_view(), name='my-borrowed'),
path('borrowed/', views.LoanedBooksListView.as_view(), name='all-borrowed'),
]
