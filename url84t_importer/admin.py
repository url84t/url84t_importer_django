from django.contrib import admin
from django import forms
from .models import DataMap, FieldMap

class DataMapForm(forms.ModelForm):
    class Meta:
        model = DataMap
        fields = '__all__'

@admin.register(DataMap)
class DataMapAdmin(admin.ModelAdmin):
    # inlines = [FieldMapInline] # Removed
    form = DataMapForm

    def get_inline_instances(self, request, obj=None):
        if obj:  # Only show FieldMapInline if a DataMap instance exists
            return [FieldMapInline(self.model, self.admin_site, obj=obj)]
        else:
            return []


class FieldMapForm(forms.ModelForm):
    model_field = forms.ChoiceField(
        choices=[]
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if 'instance' in kwargs and kwargs['instance']:
            data_map = kwargs['instance'].data_map
            available_models = data_map.get_available_models()
            self.fields['model_field'].choices = available_models


    class Meta:
        model = FieldMap
        fields = '__all__'

class FieldMapInline(admin.TabularInline):
    model = FieldMap
    extra = 1
    form = FieldMapForm


    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == 'data_map':
            kwargs['queryset'] = DataMap.objects.all()
            return forms.ModelChoiceField(queryset=DataMap.objects.all())
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

admin.site.register(FieldMap)