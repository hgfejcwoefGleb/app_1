from django.shortcuts import redirect, render
from django.urls import reverse

from integration_utils.bitrix24.bitrix_user_auth.main_auth import main_auth
from integration_utils.bitrix24.exceptions import BitrixApiError
from integration_utils.its_utils.app_get_params import get_params_from_sources

from .forms import ImportContactsForm
from .services.export_services.csv_exporter import CSVExporter
from .services.export_services.xlsx_exporter import XLSXExporter
from .services.import_services.csv_importer import CSVImporter
from .services.import_services.xlsx_importer import XLSXImporter


@main_auth(on_cookies=True)
@get_params_from_sources
def import_contacts(request):
    try:
        if request.method == "POST":
            import_contacts_form = ImportContactsForm(request.POST, request.FILES)
            if import_contacts_form.is_valid():
                but = request.bitrix_user_token
                uploaded_file = request.FILES["file"]
                file_name = uploaded_file.name.lower()
                update_existing = import_contacts_form.cleaned_data.get(
                    "update_existing", True
                )
                if file_name.endswith(".csv"):
                    csv_importer = CSVImporter(
                        but, uploaded_file, update_existing=update_existing
                    )
                    num_errors = csv_importer.import_file()
                elif file_name.endswith(".xlsx"):
                    xlsx_importer = XLSXImporter(
                        but, uploaded_file, update_existing=update_existing
                    )
                    num_errors = xlsx_importer.import_file()
                else:
                    raise ValueError(f"Неподдерживаемый формат файла: {file_name}")
                return redirect(
                    f"{reverse('import_contacts')}?success=true&num_errors={num_errors}"
                )
        else:
            import_contacts_form = ImportContactsForm()
        success_message = request.its_params.get("success")
        num_errors = request.its_params.get("num_errors")
        return render(
            request,
            "import_contacts.html",
            {
                "form": import_contacts_form,
                "show_success_message": success_message,
                "num_errors": num_errors,
            },
        )
    except BitrixApiError as e:
        print(f"Ошибка Битрикс24 при импорте контактов {e}")
        return render(
            request,
            "error.html",
            {"error_message": f"Ошибка Битрикс24 при импорте контактов: {str(e)}"},
        )
    except Exception as e:
        print(f"Ошибка при импорте контактов {e}")
        return render(
            request,
            "error.html",
            {"error_message": f"Ошибка при импорте контактов: {str(e)}"},
        )


@main_auth(on_cookies=True)
def export_contacts_csv(request):
    try:
        but = request.bitrix_user_token
        exporter = CSVExporter(but)
        return exporter.export()
    except BitrixApiError as e:
        print(f"Ошибка Битрикс24 при экспорте контактов csv {e}")
        return render(
            request,
            "error.html",
            {"error_message": f"Ошибка Битрикс24 при экспорте контактов csv: {str(e)}"},
        )
    except Exception as e:
        print(f"Ошибка при экспорте контактов csv {e}")
        return render(
            request,
            "error.html",
            {"error_message": f"Ошибка при экспорте контактов csv: {str(e)}"},
        )


@main_auth(on_cookies=True)
def export_contacts_xlsx(request):
    try:
        but = request.bitrix_user_token
        exporter = XLSXExporter(but)
        return exporter.export()
    except BitrixApiError as e:
        print(f"Ошибка Битрикс24 при экспорте контактов xlsx {e}")
        return render(
            request,
            "error.html",
            {
                "error_message": f"Ошибка Битрикс24 при экспорте контактов xlsx: {str(e)}"
            },
        )
    except Exception as e:
        print(f"Ошибка при экспорте контактов xlsx {e}")
        return render(
            request,
            "error.html",
            {"error_message": f"Ошибка при экспорте контактов xlsx: {str(e)}"},
        )
