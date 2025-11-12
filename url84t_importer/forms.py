from django import forms
from .models import DataMap

class CSVUploadForm(forms.Form):
    csv_file = forms.FileField()
    data_map = forms.ModelChoiceField(queryset=DataMap.objects.all())

    def clean_csv_file(self):
        csv_file = self.cleaned_data['csv_file']
        if not csv_file.name.endswith('.csv'):
            raise forms.ValidationError("Please upload a CSV file.")
        return csv_file