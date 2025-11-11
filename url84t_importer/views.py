from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import CSVUploadForm
from .services.csv_import_service import CSVImportService  # Import the service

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