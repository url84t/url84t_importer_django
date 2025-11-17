import csv
from typing import Dict
from .import_service_interface import ImportServiceInterface
from django.apps import apps  # Import apps to dynamically access models
from django.db import transaction, models
from url84t_importer.models import DataMap, FieldMap


class CSVImportService(ImportServiceInterface):
    def import_data(self, file_path: str, data_map_id: int) -> Dict:
        """Imports data from a CSV file based on the specified data map."""
        data_map = DataMap.objects.get(pk=data_map_id)
        field_maps = FieldMap.objects.filter(data_map=data_map)

        # Build a mapping dictionary from CSV header to model field
        mapping = {fm.csv_header: fm.model_field for fm in field_maps}

        stats = {'processed': 0, 'imported': 0, 'errors': 0, 'error_details': []}

        with open(file_path, 'r', encoding=data_map.encoding) as csvfile:
            reader = csv.DictReader(csvfile, delimiter=data_map.delimiter)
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
        """Imports a single row of data with support for relations."""
        
        # Dynamically determine the main model
        first_field_map = data_map.field_maps.first()
        if not first_field_map:
            raise ValueError("No field mappings found for this data map.")
        
        # Parse the model path for the main model
        model_path = first_field_map.model_field.split('.')[:2]
        if len(model_path) < 2:
            raise ValueError(f"Invalid model_field format: {first_field_map.model_field}")
        
        app_label, model_name = model_path[0], model_path[1]
        Model = apps.get_model(app_label, model_name)
        
        # Group mappings by model (for related models)
        model_data = {}
        relation_data = {}
        
        for csv_header, model_field_path in mapping.items():
            # Skip ignored fields
            if model_field_path == 'ignore':
                continue
                
            # Handle relations (format: app.Model.relation>field)
            if '>' in model_field_path:
                relation_path, field_name = model_field_path.split('>')
                relation_parts = relation_path.split('.')
                if len(relation_parts) < 3:
                    continue
                    
                relation_name = relation_parts[2]
                
                # Initialize relation dict if needed
                if relation_name not in relation_data:
                    relation_data[relation_name] = {}
                    
                relation_data[relation_name][field_name] = row[csv_header]
            else:
                # Regular field
                field_name = model_field_path.split('.')[-1]
                model_data[field_name] = row[csv_header]
        
        # Create or find related instances first
        relation_instances = {}
        for relation_name, data in relation_data.items():
            field = Model._meta.get_field(relation_name)
            related_model = field.related_model
            
            # For ForeignKey relations, we need to find or create the related instance
            if field.many_to_one:
                # Find by unique fields or create
                related_instance, created = self._find_or_create_related(related_model, data)
                relation_instances[relation_name] = related_instance
        
        # Add relation instances to the main model data
        for relation_name, instance in relation_instances.items():
            model_data[relation_name] = instance
        
        # Create and save the main model instance
        try:
            with transaction.atomic():
                instance = Model(**model_data)
                instance.save()
                return instance
        except Exception as e:
            raise ValueError(f"Error creating model instance: {e}")

    def _find_or_create_related(self, model, data):
        """Find a related instance by unique fields or create a new one."""
        # Try to find a unique constraint or use the first field as a lookup
        unique_fields = []
        for constraint in model._meta.constraints:
            if isinstance(constraint, models.UniqueConstraint):
                unique_fields = [field_name for field_name in constraint.fields 
                                if field_name in data]
        
        # If no unique constraint matches our data, try pk or first field
        if not unique_fields:
            if 'pk' in data or 'id' in data:
                unique_fields = ['pk' if 'pk' in data else 'id']
            else:
                # Use the first field as a lookup (not ideal, but a fallback)
                unique_fields = [list(data.keys())[0]] if data else []
        
        if unique_fields:
            # Build lookup query
            lookup = {field: data[field] for field in unique_fields if field in data}
            if lookup:
                try:
                    return model.objects.get(**lookup), False
                except model.DoesNotExist:
                    pass
                except model.MultipleObjectsReturned:
                    # If multiple objects match, we'll create a new one
                    pass
        
        # Create a new instance if we couldn't find an existing one
        instance = model(**data)
        instance.save()
        return instance, True