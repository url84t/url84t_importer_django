from django.db import models
from django.apps import apps
from django.core.exceptions import ValidationError


class DataMap(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    delimiter = models.CharField(max_length=10, default=',')  # Add delimiter field
    encoding = models.CharField(max_length=20, default='utf-8')  # Add encoding field

    def __str__(self):
        return self.name

    def get_available_models(self):
        """
        Returns a list of available models in the Django project.
        Each item is a tuple (app_label.model_name, verbose_name).
        """
        model_list = []
        for app_config in apps.get_app_configs():
            for model in app_config.get_models():
                model_list.append(
                    (f"{model._meta.app_label}.{model.__name__}", model._meta.verbose_name)
                )
        return model_list


class FieldMap(models.Model):
    data_map = models.ForeignKey(DataMap, on_delete=models.CASCADE, related_name='field_maps')
    csv_header = models.CharField(max_length=255)
    model_field = models.CharField(max_length=255)  # e.g., 'my_app.MyModel.field_name'

    def __str__(self):
        return f"{self.csv_header} -> {self.model_field}"

    def clean(self):
        """
        Validates that the model_field string is a valid path to a field.
        """
        try:
            app_label, model_name, field_name = self.model_field.split('.')
            Model = apps.get_model(app_label, model_name)
            Model._meta.get_field(field_name)  # Raises DoesNotExist if field doesn't exist
        except ValueError:
            raise ValidationError(
                "model_field must be in the format 'app_label.ModelName.field_name'"
            )
        except LookupError:
            raise ValidationError(
                "Invalid app_label or model_name.  Please check your settings."
            )
        except models.fields.FieldDoesNotExist:
            raise ValidationError(f"Field '{field_name}' does not exist on model '{model_name}'.")

    def save(self, *args, **kwargs):
        self.full_clean()  # Validate before saving
        super().save(*args, **kwargs)