from django.urls import path
from . import views

urlpatterns = [
    path('upload/', views.upload_csv, name='upload_csv'),
    path('get_model_fields/', views.get_model_fields, name='get_model_fields'), # Add this line
]