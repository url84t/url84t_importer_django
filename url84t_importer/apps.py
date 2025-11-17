from django.apps import AppConfig
import os

class Url84TImporterConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'url84t_importer'
    path = os.path.dirname(os.path.abspath(__file__))
    
def ready(self):
    # Safe initialization to prevent issues during testing
    try:
        # Your initialization code
        pass
    except Exception as e:
        import logging
        logging.getLogger(__name__).warning(f"Error during initialization: {e}")