# url84t_importer/management/commands/create_test_map.py
import os
from django.core.management.base import BaseCommand
from url84t_importer.models import DataMap, FieldMap

class Command(BaseCommand):
    help = 'Creates a test data map for development purposes'

    def add_arguments(self, parser):
        parser.add_argument('--model', type=str, help='Target model in format app_label.model_name')
        
    def handle(self, *args, **options):
        model_path = options.get('model') or 'auth.User'
        
        # Create a data map
        data_map = DataMap.objects.create(
            name="Test Map",
            description="Created via management command",
            delimiter=',',
            encoding='utf-8'
        )
        
        # Create field mappings - these are generic examples
        mappings = [
            # Format: CSV header, model field path
            ('id', f'{model_path}.id'),
            ('name', f'{model_path}.username' if 'auth.User' in model_path else f'{model_path}.name'),
            ('email', f'{model_path}.email'),
            ('description', 'ignore')
        ]
        
        for csv_header, model_field in mappings:
            if model_field != 'ignore':
                FieldMap.objects.create(
                    data_map=data_map,
                    csv_header=csv_header,
                    model_field=model_field
                )
                
        self.stdout.write(self.style.SUCCESS(
            f'Created test data map (ID: {data_map.id}) with {len(mappings)} field mappings'
        ))