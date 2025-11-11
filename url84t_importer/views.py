from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
from django.apps import apps
from .forms import CSVUploadForm
from .services.csv_import_service import CSVImportService  # Import the service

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

            # Save the uploaded file temporarily
            with open('temp.csv', 'wb+') as destination:
                for chunk in csv_file.chunks():
                    destination.write(chunk)

            # Use the CSVImportService to import the data
            csv_service = CSVImportService()
            stats = csv_service.import_data('temp.csv', data_map_id) # Pass the file path

            messages.success(request, f"Import completed.  Stats: {stats}")  # Display import statistics
            return redirect('upload_csv')  # Redirect to the upload page

        else:
            messages.error(request, "Form submission failed.")
    else:
        form = CSVUploadForm()
    return render(request, 'url84t_importer/upload_csv.html', {'form': form})