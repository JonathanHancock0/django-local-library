import datetime as dt

from django import forms
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

class RenewBookForm(forms.Form):
    renewal_date = forms.DateField(help_text='Enter the date in the next four weeks')

    def clean_renewal_date(self):
        data = self.cleaned_data['renewal_date']

        if data < dt.date.today():
            #Somewhere in the code gettext_lazy() is imported as _, this will translate text
            raise ValidationError(_('Invalid data - cannot be in the past'))
        if data > dt.date.today() + dt.timedelta(weeks=4):
            raise ValidationError(_('Invalid data - cannot borrow for more than 4 weeks'))

        return data