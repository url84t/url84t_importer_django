import tempfile, os, csv
from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
from django.apps import apps
from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
from django.apps import apps
from .services.csv_import_service import CSVImportService  # Import the service
from .forms import CSVPreviewForm, DataMapForm, FieldMapFormSet
from .models import DataMap, FieldMap

def get_model_fields(request):
    """
    Returns a list of fields for the specified model.
    """
    app_label = request.GET.get('app_label')
    model_name = request.GET.get('model_name')

    try:
        Model = apps.get_model(app_label, model_name)
        fields = [field.name for field in Model._meta.get_fields() if not field.is_relation]
        return JsonResponse({'fields': fields})
    except LookupError:
        return JsonResponse({'error': 'Invalid app label or model name'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

   
def upload_csv(request):
    if request.method == 'POST':
        form = CSVUploadForm(request.POST, request.FILES)
        if form.is_valid():
            csv_file = form.cleaned_data['csv_file']
            data_map_id = form.cleaned_data['data_map'].id
   
            # Create a temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.csv') as temp_file:
                for chunk in csv_file.chunks():
                    temp_file.write(chunk)
                temp_file_path = temp_file.name
   
            try:
                # Use the CSVImportService to import the data
                csv_service = CSVImportService()
                stats = csv_service.import_data(temp_file_path, data_map_id)
   
                messages.success(request, f"Import completed. Stats: {stats}")
                return redirect('upload_csv')
            finally:
                # Clean up the temporary file
                if os.path.exists(temp_file_path):
                    os.unlink(temp_file_path)


def create_data_map(request):
    """View for creating a new data map with CSV preview and field mapping."""
    if request.method == 'POST':
        # Check if this is the first step (CSV preview) or second step (form submission)
        if 'preview_csv' in request.POST:
            # Handle CSV preview
            preview_form = CSVPreviewForm(request.POST, request.FILES)
            if preview_form.is_valid() and 'csv_file' in request.FILES:
                csv_file = request.FILES['csv_file']
                
                # Read CSV headers
                csv_data = csv_file.read().decode('utf-8')
                reader = csv.reader(csv_data.splitlines())
                csv_headers = next(reader)  # Get headers
                
                # Create initial form with csv file info
                data_map_form = DataMapForm(initial={
                    'name': csv_file.name.replace('.csv', ''),
                    'delimiter': ',',
                    'encoding': 'utf-8',
                })
                
                # Get available models
                available_models = []
                for app_config in apps.get_app_configs():
                    for model in app_config.get_models():
                        if model._meta.app_label not in ['admin', 'contenttypes', 'auth', 'sessions']:
                            available_models.append(
                                (f"{model._meta.app_label}.{model.__name__}", 
                                 f"{model._meta.verbose_name}")
                            )
                
                # Create forms for field mapping
                FieldMapFormSet = formset_factory(FieldMapForm, extra=len(csv_headers))
                initial_data = [{'csv_header': header} for header in csv_headers]
                field_map_formset = FieldMapFormSet(initial=initial_data)
                
                return render(request, 'url84t_importer/create_data_map.html', {
                    'preview_form': preview_form,
                    'data_map_form': data_map_form,
                    'field_map_formset': field_map_formset,
                    'csv_headers': csv_headers,
                    'available_models': available_models,
                    'enumerate_headers': list(enumerate(csv_headers)),  # Add this line
                })
            else:
                # Invalid form, show errors
                return render(request, 'url84t_importer/create_data_map.html', {
                    'preview_form': preview_form
                })
        else:
            # Handle form submission (step 2)
            data_map_form = DataMapForm(request.POST)
            field_map_formset = FieldMapFormSet(request.POST)
            
            if data_map_form.is_valid() and field_map_formset.is_valid():
                # Save the data map
                data_map = data_map_form.save()
                
                # Save field mappings
                for form in field_map_formset:
                    if form.cleaned_data and form.cleaned_data.get('csv_header') and form.cleaned_data.get('model_field'):
                        field_map = FieldMap(
                            data_map=data_map,
                            csv_header=form.cleaned_data['csv_header'],
                            model_field=form.cleaned_data['model_field']
                        )
                        field_map.save()
                
                messages.success(request, "Data map created successfully.")
                return redirect('upload_csv')  # Redirect to upload page
    else:
        # Initial GET - show CSV upload form
        preview_form = CSVPreviewForm()
    
    return render(request, 'url84t_importer/create_data_map.html', {
        'preview_form': preview_form
    })

def get_model_fields(request):
    """AJAX endpoint to get model fields for the selected model."""
    app_label, model_name = request.GET.get('model').split('.')
    
    try:
        Model = apps.get_model(app_label, model_name)
        fields = []
        
        # Get fields
        for field in Model._meta.get_fields():
            if not field.is_relation:
                fields.append({
                    'name': field.name,
                    'type': field.get_internal_type(),
                    'path': f"{app_label}.{model_name}.{field.name}"
                })
        
        # Add "Ignore" option
        fields.append({
            'name': '-- Ignore this column --',
            'type': 'ignore',
            'path': 'ignore'
        })
                
        return JsonResponse({'fields': fields})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)