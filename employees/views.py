from django.contrib import messages
from django.shortcuts import redirect, render

from integration_utils.bitrix24.bitrix_user_auth.main_auth import main_auth
from integration_utils.bitrix24.exceptions import BitrixApiError

from .services.call_services import CallService
from .services.hierarchy_service import HierarchyService


@main_auth(on_cookies=True)
def employees_table(request):
    try:
        but = request.bitrix_user_token
        service = HierarchyService(but)
        c_s = CallService(but)
        calls_history = c_s.return_calls_history()
        for call in calls_history:
            if not call.get("PORTAL_USER_ID"):
                raise BytrixApiError("Cannot find ID of user call")
        emplys_ids = [call["PORTAL_USER_ID"] for call in calls_history]
        emplys_ids = {id_: emplys_ids.count(id_) for id_ in emplys_ids}
        hierarchy = service.make_flat_hierarchy(emplys_ids)
        context = {
            "employees": hierarchy,
        }
        return render(request, "employees_table.html", context)
    except BitrixApiError as e:

        return render(
            request,
            "error.html",
            {
                "error_message": f"Произошла ошибка Битрикс24 при создании таблицы сотрудников: {str(e)}"
            },
        )
    except Exception as e:
        return render(
            request,
            "error.html",
            {
                "error_message": f"Произошла ошибка при создании таблицы сотрудников: {str(e)}"
            },
        )


@main_auth(on_cookies=True)
def generate_calls(request):
    try:
        but = request.bitrix_user_token
        call_service = CallService(but)
        call_service.registrate_calls(1)
        messages.success(request, "Звонки успешно сгенерированы!")
        return redirect("employees_table")
    except BitrixApiError as e:
        return render(
            request,
            "error.html",
            {
                "error_message": f"Произошла ошибка Битрикс24 при создании тестовых звонков: {str(e)}"
            },
        )
    except Exception as e:
        return render(
            request,
            "error.html",
            {
                "error_message": f"Произошла ошибка при создании тестовых звонков: {str(e)}"
            },
        )
