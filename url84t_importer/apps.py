from django.apps import AppConfig
import os

class Url84TImporterConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'url84t_importer'
    path = os.path.dirname(os.path.abspath(__file__))
    
    def ready(self):
        # Any initialization code you need
        pass