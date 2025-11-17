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
    # Changed to support relations like app.Model.relation>field
    model_field = models.CharField(max_length=255)
    is_relation = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.csv_header} -> {self.model_field}"

    def clean(self):
        """
        Validates that the model_field string is a valid path to a field.
        Supports both direct fields and relation paths.
        """
        if self.model_field == 'ignore':
            return  # Skip validation for ignored fields

        try:
            # Handle relation paths (format: app.Model.relation>field)
            if '>' in self.model_field:
                relation_path, field_name = self.model_field.split('>')
                relation_parts = relation_path.split('.')
                
                if len(relation_parts) < 3:
                    raise ValueError("Invalid relation path format")
                
                app_label, model_name, relation_name = relation_parts[0], relation_parts[1], relation_parts[2]
                
                # Validate the main model and relation
                Model = apps.get_model(app_label, model_name)
                relation_field = Model._meta.get_field(relation_name)
                
                if not hasattr(relation_field, 'related_model'):
                    raise ValueError(f"Field '{relation_name}' is not a relation")
                
                # Validate the related model's field
                related_model = relation_field.related_model
                related_model._meta.get_field(field_name)
                
                self.is_relation = True
            else:
                # Regular field validation
                app_label, model_name, field_name = self.model_field.split('.')
                Model = apps.get_model(app_label, model_name)
                Model._meta.get_field(field_name)
                self.is_relation = False
                
        except ValueError:
            raise ValidationError("model_field must be in the format 'app_label.ModelName.field_name' or 'app_label.ModelName.relation>field_name'")
        except LookupError:
            raise ValidationError("Invalid app_label or model_name. Please check your settings.")
        except models.fields.FieldDoesNotExist:
            raise ValidationError(f"Field '{field_name}' does not exist on the specified model.")