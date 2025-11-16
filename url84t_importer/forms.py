from django import forms
from django.forms import formset_factory
from .models import DataMap, FieldMap

class CSVUploadForm(forms.Form):
    csv_file = forms.FileField()
    data_map = forms.ModelChoiceField(queryset=DataMap.objects.all())

    def clean_csv_file(self):
        csv_file = self.cleaned_data['csv_file']
        if not csv_file.name.endswith('.csv'):
            raise forms.ValidationError("Please upload a CSV file.")
        return csv_file

class CSVPreviewForm(forms.Form):
    csv_file = forms.FileField(
        label="Upload CSV for mapping",
        help_text="Upload a sample CSV file to create mappings from."
    )

class DataMapForm(forms.ModelForm):
    class Meta:
        model = DataMap
        fields = ['name', 'description', 'delimiter', 'encoding']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'delimiter': forms.TextInput(attrs={'size': 1}),
        }

class FieldMapForm(forms.Form):
    csv_header = forms.CharField(widget=forms.HiddenInput())
    model_field = forms.ChoiceField(
        choices=[('', 'Select field or ignore')],
        required=False,
        widget=forms.Select(attrs={'class': 'model-field-select'})
    )

FieldMapFormSet = formset_factory(FieldMapForm, extra=0)