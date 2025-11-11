from django.db import models

class DataMap(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    # ... other fields like source file type, delimiter, etc.

    def __str__(self):
        return self.name

class FieldMap(models.Model):
    data_map = models.ForeignKey(DataMap, on_delete=models.CASCADE, related_name='field_maps')
    csv_header = models.CharField(max_length=255)
    model_field = models.CharField(max_length=255) # e.g., 'my_app.MyModel.field_name'

    def __str__(self):
        return f"{self.csv_header} -> {self.model_field}"