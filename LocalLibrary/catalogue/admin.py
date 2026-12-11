from django.contrib import admin
from .models import Author, Genre, Book, BookInstance, Language

admin.site.register(Genre)
admin.site.register(Language)

class BooksInstanceInline(admin.TabularInline):
    model = BookInstance
    extra = 0               #We don't want the user creating any more instances from here

@admin.register(BookInstance)
class BookInstanceAdmin(admin.ModelAdmin):
    list_display = ('book', 'status', 'borrower', 'due_back', 'id')
    list_filter = ('status', 'due_back')
    fieldsets = (
        (None, {'fields': ('book', 'imprint', 'id')}),
        ('Availability', {'fields': ('status', 'due_back', 'borrower')}),
    )

class BooksInline(admin.TabularInline):
    model = Book
    extra = 0

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    # Because Book-Genre is M2M we need to use the display function (which is expensive)
    list_display = ('title', 'author', 'display_genre')
    #Also displays the book instances
    inlines = [BooksInstanceInline]

@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'last_name', "date_of_birth", "date_of_death")
    #Tuple means put them on the same row
    fields = ('first_name', 'last_name', ('date_of_birth', 'date_of_death'))
    inlines = [BooksInline]
