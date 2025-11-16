from django.contrib import admin
from django import forms
from .models import DataMap, FieldMap

class DataMapForm(forms.ModelForm):
    class Meta:
        model = DataMap
        fields = '__all__'

@admin.register(DataMap)
class DataMapAdmin(admin.ModelAdmin):
    form = DataMapForm
    
    def get_inline_instances(self, request, obj=None):
        if obj:  # Only show FieldMapInline if a DataMap instance exists
            return [FieldMapInline(self.model, self.admin_site)]
        else:
            return []

class FieldMapForm(forms.ModelForm):
    class Meta:
        model = FieldMap
        fields = '__all__'
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        instance = kwargs.get('instance')
        
        # If we have an instance with a data_map, populate model field choices
        if instance and hasattr(instance, 'data_map') and instance.data_map:
            data_map = instance.data_map
            available_models = data_map.get_available_models()
            
            # Create choices for model_field as (value, display_text) tuples
            model_field_choices = []
            for app_model_key, model_verbose_name in available_models:
                app_label, model_name = app_model_key.split('.')
                Model = apps.get_model(app_label, model_name)
                
                # Get all non-relation fields for this model
                for field in Model._meta.get_fields():
                    if not field.is_relation:
                        field_path = f"{app_label}.{model_name}.{field.name}"
                        display_text = f"{model_verbose_name} → {field.name}"
                        model_field_choices.append((field_path, display_text))
            
            # Replace the model_field with a dropdown of choices
            self.fields['model_field'] = forms.ChoiceField(
                choices=model_field_choices,
                help_text="Select the destination field for this mapping"
            )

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