import tempfile, os, csv
from django.shortcuts import render, redirect, HttpResponse
from django.contrib import messages
from django.http import JsonResponse
from django.apps import apps
from django.forms import formset_factory
from .services.csv_import_service import CSVImportService
from .forms import CSVPreviewForm, DataMapForm, FieldMapForm, CSVUploadForm
from .models import DataMap, FieldMap

   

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
    # Define FieldMapFormSet at the function level to ensure it's available in all branches
    FieldMapFormSet = formset_factory(FieldMapForm, extra=0)
    
    if request.method == 'POST':
        try:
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
                
                    # Create forms for field mapping - note we use the formset_factory defined above
                    initial_data = [{'csv_header': header} for header in csv_headers]
                    field_map_formset = FieldMapFormSet(initial=initial_data)
                    
                    print(f"CSV Headers: {csv_headers}")
                    print(f"Available Models: {available_models}")
                    
                    return render(request, 'url84t_importer/create_data_map.html', {
                        'preview_form': preview_form,
                        'data_map_form': data_map_form,
                        'field_map_formset': field_map_formset,
                        'csv_headers': csv_headers,
                        'available_models': available_models,
                        'enumerate_headers': list(enumerate(csv_headers)),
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
                    try:
                        print(f"Data Map Form Valid: {data_map_form.is_valid()}")
                        print(f"Field Map Formset Valid: {field_map_formset.is_valid()}")
                        
                        # Save the data map
                        data_map = data_map_form.save()
                        
                        # Save field mappings
                        for form in field_map_formset:
                            if form.cleaned_data and form.cleaned_data.get('csv_header') and form.cleaned_data.get('model_field'):
                                print(f"CSV Header: {form.cleaned_data['csv_header']}, Model Field: {form.cleaned_data['model_field']}")
                                
                                field_map = FieldMap(
                                    data_map=data_map,
                                    csv_header=form.cleaned_data['csv_header'],
                                    model_field=form.cleaned_data['model_field']
                                )
                                field_map.save()
                                
                        messages.success(request, "Data map created successfully.")
                        return redirect('upload_csv')  # Redirect to upload page
                    except Exception as e:
                        print(f"Error saving DataMap: {e}")
                        return render(request, 'url84t_importer/create_data_map.html', {
                            'data_map_form': data_map_form,
                            'field_map_formset': field_map_formset,
                            'csv_headers': csv_headers,
                            'available_models': available_models,
                            'enumerate_headers': list(enumerate(csv_headers)),
                        })
                else:
                    # If the form is invalid, we still need to define preview_form to avoid the UnboundLocalError
                    preview_form = CSVPreviewForm()
        except Exception as e:
            print(f"Unexpected error: {e}")
            return HttpResponse(str(e))
    else:
        # Initial GET - show CSV upload form
        preview_form = CSVPreviewForm()
    
    return render(request, 'url84t_importer/create_data_map.html', {
        'preview_form': preview_form
    })

def get_model_fields(request):
    """AJAX endpoint to get model fields and relations for the selected model."""
    app_label, model_name = request.GET.get('model').split('.')
    
    try:
        Model = apps.get_model(app_label, model_name)
        fields = []
        relations = []
        
        # Get regular fields
        for field in Model._meta.get_fields():
            if not field.is_relation:
                fields.append({
                    'name': field.name,
                    'type': field.get_internal_type(),
                    'path': f"{app_label}.{model_name}.{field.name}"
                })
            # Get relations (ForeignKey, OneToOne, ManyToMany)
            elif hasattr(field, 'related_model') and field.related_model:
                related_app = field.related_model._meta.app_label
                related_model = field.related_model.__name__
                relations.append({
                    'name': field.name,
                    'type': field.__class__.__name__,
                    'path': f"{app_label}.{model_name}.{field.name}",
                    'related_model': f"{related_app}.{related_model}"
                })
        
        # Add "Ignore" option
        fields.append({
            'name': '-- Ignore this column --',
            'type': 'ignore',
            'path': 'ignore'
        })
                
        return JsonResponse({
            'fields': fields,
            'relations': relations
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)