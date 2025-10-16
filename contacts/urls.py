from django.urls import path

from .views import export_contacts_csv, export_contacts_xlsx, import_contacts

urlpatterns = [
    path("import_contacts/", import_contacts, name="import_contacts"),
    path("export_contacts_csv/", export_contacts_csv, name="export_contacts_csv"),
    path("export_contacts_xlsx/", export_contacts_xlsx, name="export_contacts_xlsx"),
]
