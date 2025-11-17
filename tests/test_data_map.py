# tests/test_data_map.py
import os
import tempfile
import csv
from django.test import TestCase, Client
from django.urls import reverse
from url84t_importer.models import DataMap, FieldMap

class DataMapTestCase(TestCase):
    def setUp(self):
        # Create a temporary CSV file for testing
        self.temp_csv = tempfile.NamedTemporaryFile(delete=False, suffix='.csv')
        self.csv_writer = csv.writer(self.temp_csv)
        
        # Write header and sample data
        self.csv_writer.writerow(['name', 'email', 'phone'])
        self.csv_writer.writerow(['Test User', 'test@example.com', '555-1234'])
        self.temp_csv.close()
        
        # Set up the client
        self.client = Client()
        
    def tearDown(self):
        # Clean up temporary file
        os.unlink(self.temp_csv.name)
        
    def test_create_data_map(self):
        """Test creation of a data map through the API"""
        # Step 1: Upload CSV for preview
        with open(self.temp_csv.name, 'rb') as csv_file:
            response = self.client.post(
                reverse('create_data_map'),
                {'preview_csv': True, 'csv_file': csv_file},
                format='multipart'
            )
        self.assertEqual(response.status_code, 200)
        
        # Step 2: Create the data map with field mappings
        data = {
            'name': 'Test Map',
            'description': 'Created by test',
            'delimiter': ',',
            'encoding': 'utf-8',
            'form-TOTAL_FORMS': '3',
            'form-INITIAL_FORMS': '3',
            'form-MIN_NUM_FORMS': '0',
            'form-MAX_NUM_FORMS': '1000',
            'form-0-csv_header': 'name',
            'form-0-model_field': 'auth.User.username',
            'form-1-csv_header': 'email',
            'form-1-model_field': 'auth.User.email',
            'form-2-csv_header': 'phone',
            'form-2-model_field': 'ignore',
        }
        
        response = self.client.post(reverse('create_data_map'), data)
        self.assertEqual(response.status_code, 302)  # Should redirect after success
        
        # Verify data map was created
        self.assertEqual(DataMap.objects.count(), 1)
        data_map = DataMap.objects.first()
        self.assertEqual(data_map.name, 'Test Map')
        
        # Verify field maps were created
        self.assertEqual(FieldMap.objects.count(), 2)  # Should have 2 mappings (excluding 'ignore')
        
        # Clean up
        data_map.delete()
        self.assertEqual(DataMap.objects.count(), 0)