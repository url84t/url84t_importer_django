from django.urls import path
from . import views

urlpatterns = [
    path('upload/', views.upload_csv, name='upload_csv'),
    path('data-maps/create/', views.create_data_map, name='create_data_map'),
    path('get_model_fields/', views.get_model_fields, name='get_model_fields'),
    # Add more URLs as needed
]