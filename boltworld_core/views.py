from django.shortcuts import render
from django.http import HttpResponseRedirect, HttpResponse
from .forms import LoginForm
from .models import LoginCredentialsModel
from django.views import View
from django.core.exceptions import ValidationError
from django.core.files.storage import FileSystemStorage
import os
from django.conf import settings
from dotenv import load_dotenv
import sys
from pathlib import Path
import json

# Determine base directory for PyInstaller
if getattr(sys, 'frozen', False):
    # Running in PyInstaller bundle
    BASE_DIR = Path(sys._MEIPASS)
    # Load .env from the bundle
    dotenv_path = os.path.join(sys._MEIPASS, '.env')
else:
    # Running in normal Python environment
    BASE_DIR = Path(__file__).resolve().parent.parent
    dotenv_path = os.path.join(BASE_DIR, '.env')

# Load environment variables
load_dotenv(dotenv_path)

EXCEL_FILENAME = os.getenv("EXCEL_FILENAME")
HEADERS = os.getenv("EXCEL_HEADERS")
HEADERS = HEADERS[1::]
HEADERS = HEADERS[:55:]
HEADERS = HEADERS.split(',')
LOGGER_NAME = os.getenv('LOGGER_NAME')
LOGGER_DIR = os.getenv('LOGGER_DIR')

# HEADERS = json.dumps(HEADERS)

# Login
class LoginView(View):
    def get(self, request):
        form = LoginForm()
        return render(request, 'boltworld_core/index.html', {
            'form': form
        })

    def post(self, request):
        form = LoginForm(request.POST)
        if form.is_valid():
            # checking for natching credentials in DB
            old_data = LoginCredentialsModel.objects.filter(username=form.cleaned_data['username'], password=form.cleaned_data['password']).values()
            if old_data:
                old_data = old_data.get()
                context = {
                    'data': form.cleaned_data
                }
                return HttpResponseRedirect('/homepage', context)
        print("Match not found")
        form.add_error(field='username', error=ValidationError('credentials do not match'))
        form.add_error(field='password', error=ValidationError('credentials do not match'))
        return render(request, "boltworld_core/index.html", {
            "form": form
        })


# Process PDF
class ProcessPDFView(View):
    def post(self, request):
        check = request.FILES.get('pdf_file')
        if check:
            filename = ''
            for file_name, file in request.FILES.items():
                filename = request.FILES[file_name].name
            # this line saves the file on the server, remember to delete it afterwards
            fs = FileSystemStorage(location=os.path.join(settings.MEDIA_ROOT, 'uploads/pdfs'))
            filename = fs.save(check.name, check)
            file_path = fs.path(filename)

            # handling pdf processing from here
            from .handlers import PDFHandler
            obj = PDFHandler(filename=file_path)
            obj.open()
            order_details = obj.fetch_order_details(o_type='web')
            # writing orders on the excel file
            from .handlers import ExcelHandler
            from .logging import Logging
            logger = Logging(log=False, logger_name=LOGGER_NAME, logger_directory=LOGGER_DIR)
            logger.verbose = False
            excel_handler = ExcelHandler(logger=logger, filename=EXCEL_FILENAME)
            wb = excel_handler.open_file(headers=HEADERS, create_file=True)
            excel_handler.write(worksheet=wb.active, data=order_details, duplication_list=True)
            code = excel_handler.save(workbook=wb)
            if code == 101:
                # it means that the file is already opened and we need to give an alert to user to close it
                return render(request, 'boltworld_core/homepage.html', {
                    "file_already_opened": True
                })
            data = {
                'orders': order_details
            }
            os.remove(file_path)
        return render(request, 'boltworld_core/orders.html', data)

# Homepage
def homepage(request):
    return render(request, 'boltworld_core/homepage.html')