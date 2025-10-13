import os

from django.http import JsonResponse
from django.shortcuts import render
from dotenv import load_dotenv

from integration_utils.bitrix24.bitrix_user_auth.main_auth import main_auth
from integration_utils.bitrix24.exceptions import BitrixApiError

from .services.CompanyService import CompanyService  # , get_coordinates

load_dotenv()


@main_auth(on_cookies=True)
def get_companies(request):
    try:
        but = request.bitrix_user_token
        cs = CompanyService(but)
        cs.get_coordinates()
        companies_with_addresses = cs.companies_with_address
        return JsonResponse(companies_with_addresses)
    except BitrixApiError as e:
        return render(
            request,
            "error.html",
            {
                "error_message": f"Произошла ошибка Битрикс24 при получении информации о сотрудниках: {str(e)}"
            },
        )
    except Exception as e:
        return render(
            request,
            "error.html",
            {
                "error_message": f"Произошла неизвестная ошибка при получении информации о сотрудниках: {str(e)}"
            },
        )


@main_auth(on_cookies=True)
def company_map(request):
    YANDEX_API_KEY = os.environ.get("YANDEX_API_KEY")
    return render(request, "company_on_map.html", {"YANDEX_API_KEY": YANDEX_API_KEY})
