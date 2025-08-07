from django import forms
from .models import Location, Category

class LocationForm(forms.ModelForm):
    class Meta:
        model = Location
        fields = ['name', 'address', 'description', 'categories']

    def clean_name(self):
        name = self.cleaned_data.get('name')
        if len(name) < 3:
            raise forms.ValidationError("Назва має містити щонайменше 3 символи.")
        return name
