# url84t-importer-django

Mappable importer for data importing from files into Django models.

## Installation

1.  **Install the package:**
```
pip install url84t-importer-django
```
1.  **Add `url84t_importer` to your `INSTALLED_APPS` and configure `TEMPLATES` in your `settings.py`:**
```
# settings.py
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INSTALLED_APPS = [
    ...
    'url84t_importer.apps.Url84TImporterConfig',
    ...
]

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [os.path.join(BASE_DIR, 'templates')],  # Make sure this is configured correctly
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]
```
1.    *Ensure that the `DIRS` setting in `TEMPLATES` points to the correct location for your project's templates directory. If you don't have a `templates` directory in your project root, you can remove the `DIRS` line.*
1. **Include the app's URLs in your project's `urls.py`:**
```
# urls.py
from django.urls import path, include

urlpatterns = [
    ...
    path('url84t_importer/', include('url84t_importer.urls')),
    ...
]
```

1.  **Run migrations:**
```
python manage.py migrate
```

## Usage
### Create a Data Map
[Describe how to create a data map in the Django admin.]
### Upload a CSV File
[Describe how to upload a CSV file using the provided form.]
## Supported File Formats
- CSV
## Contributing
[Add contribution guidelines]
## License
[Add license information]