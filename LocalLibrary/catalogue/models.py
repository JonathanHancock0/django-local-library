from datetime import date
from django.conf import settings
from django.db import models
from django.db.models import UniqueConstraint
from django.db.models.functions import Lower
from django.urls import reverse

import uuid

class Author(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    date_of_birth = models.DateField(null=True, blank=True)
    date_of_death = models.DateField('Died', null=True, blank=True)

    class Meta:
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    def get_absolute_url(self):
        """Returns the URL to access a particular instance of the model."""
        return reverse('author-detail', args=[str(self.id)])

class Genre(models.Model):
    name = models.CharField(max_length=200, unique=True, help_text="What genre of book is this?")

    class Meta:
        ordering = ['name']
        #Demands that the (lower case version of the) name is unique
        constraints = [
            UniqueConstraint(
                Lower('name'),
                name='genre_name_case_insensitive_unique',
                violation_error_message="Genre already exists (case-insensitive match)"
            )
        ]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        """Object is located at .../genre-detail/id/"""
        return reverse('genre-detail', args=[str(self.id)])

class Language(models.Model):
    name = models.CharField(max_length=200, unique=True, help_text="What language is this?")

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('language-detail', args=[str(self.id)])

class Book(models.Model):
    """
    Child of author
    M2M with genre
    Child of language
    """

    title = models.CharField(max_length=200, help_text='Title of the book')
    #When book is deleted, delete author IF they have no other books
    #If no author is provided store as NULL
    author = models.ForeignKey(Author, on_delete=models.RESTRICT, null=True)
    summary = models.TextField(max_length=1000, help_text="Summary of the book")
    #Name needs to be spelled explicitly, as conversion from variable_name to Variable Name would give ISBN
    isbn = models.CharField('ISBN', max_length=17, help_text='ISBN of the book', unique=True)
    genre = models.ManyToManyField(Genre, help_text="Select genres for the book")
    language = models.ForeignKey(Language, on_delete=models.RESTRICT, null=True)

    class Meta:
        ordering = ['title', 'author']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        """Returns the URL to access a particular instance of the model."""
        return reverse('book-detail', args=[str(self.id)])

    def display_genre(self):
        """
        Required for showing the genre in admin panel
        """
        return ', '.join([genre.name for genre in self.genre.all()[:3]])

    #What the function should be called in the admin panel
    display_genre.short_description = 'Genre'

class BookInstance(models.Model):
    """
    Child of Book
    Child of User
    """
    #Used to generate a globally unique ID and est it as primary key
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, help_text='Unique ID for this particular book across whole library')
    due_back = models.DateField(null=True, blank=True)
    #If a copy is destroyed, set book record to NULL if there were no more of it
    book = models.ForeignKey(Book, on_delete=models.RESTRICT)
    imprint = models.CharField(max_length=200, help_text='Specific release of the book')

    class LoanStatus(models.TextChoices):
        MAINTENANCE = 'm', 'Maintenance'
        ON_LOAN = 'o', 'On loan'
        AVAILABLE = 'a', 'Available'
        RESERVED = 'r', 'Reserved'

    status = models.CharField(
        max_length=1,
        choices=LoanStatus,
        blank=True,
        default=LoanStatus.MAINTENANCE,
        help_text='Book availability',
    )

    #Could just import User class from django.contrib.auth.models if we don't want to customise
    borrower = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ['due_back']
        permissions = (("can_mark_returned", "Set book as returned"),)

    def __str__(self):
        return f"{self.book.title}-{self.id}"

    @property
    def is_overdue(self):
        """Checks the due date to see if the book is overdue"""
        return bool(self.due_back and date.today() > self.due_back)