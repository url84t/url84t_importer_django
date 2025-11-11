import csv
from typing import Dict
from .import_service_interface import ImportServiceInterface
from django.apps import apps  # Import apps to dynamically access models
from django.db import transaction
from url84t_importer.models import DataMap, FieldMap


class CSVImportService(ImportServiceInterface):
    def import_data(self, file_path: str, data_map_id: int) -> Dict:
        """Imports data from a CSV file based on the specified data map."""
        data_map = DataMap.objects.get(pk=data_map_id)
        field_maps = FieldMap.objects.filter(data_map=data_map)

        # Build a mapping dictionary from CSV header to model field
        mapping = {fm.csv_header: fm.model_field for fm in field_maps}

        stats = {'processed': 0, 'imported': 0, 'errors': 0, 'error_details': []}

        with open(file_path, 'r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                stats['processed'] += 1
                try:
                    self._import_row(row, mapping, data_map)
                    stats['imported'] += 1
                except Exception as e:
                    stats['errors'] += 1
                    stats['error_details'].append(str(e))  # More specific error logging
                    print(f"Error importing row: {e}") # Log the error during development

        return stats


    def _import_row(self, row: Dict, mapping: Dict, data_map: DataMap):
        """Imports a single row of data."""

        # Dynamically determine the model from the first field mapping
        first_field_map = data_map.field_maps.first()
        if not first_field_map:
            raise ValueError("No field mappings found for this data map.")

        model_path = first_field_map.model_field.split('.')[:-1]
        if len(model_path) < 2:
            raise ValueError(f"Invalid model_field format: {first_field_map.model_field}.  Expected app_label.ModelName.field_name")
        app_label, model_name = model_path[0], model_path[1]
        Model = apps.get_model(app_label, model_name)

        # Prepare data for model creation
        data = {}
        for csv_header, model_field_path in mapping.items():
            field_name = model_field_path.split('.')[-1] # Extract the field name
            data[field_name] = row[csv_header]

        # Create and save the model instance
        try:
            with transaction.atomic(): # Use atomic transactions for data integrity
                instance = Model(**data)
                instance.save()
        except Exception as e:
             raise ValueError(f"Error creating model instance: {e}")



# Example Usage (in views.py or a management command):
# csv_service = CSVImportService()
# stats = csv_service.import_data('/path/to/your/file.csv', data_map_id=1)
# print(stats)