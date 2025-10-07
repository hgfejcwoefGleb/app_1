import logging

from django.conf import settings
from django.shortcuts import render
from integration_utils.bitrix24.bitrix_user_auth.main_auth import main_auth
from integration_utils.its_utils.app_get_params import get_params_from_sources

logger = logging.getLogger(__name__)


@main_auth(on_cookies=True)
def show_deals_funcs(request):
    try:
        app_settings = settings.APP_SETTINGS
        return render(request, "deals_page.html", {"app_setting": app_settings})
    except Exception as e:
        logger.error(e)
        return render(
            request, "error.html", {"error_message": f"Произошла ошибка: {str(e)}"}
        )


@main_auth(on_cookies=True)
@get_params_from_sources
def export_deals(request):
    """Функция для получения последних 10 активных сделок"""
    try:
        but = request.bitrix_user_token
        if not but:
            raise RuntimeError("Нет активного админского токена для получения сделок")
        deals = but.call_list_method(
            "crm.deal.list",
            {
                "select": [
                    "ID",
                    "TITLE",
                    "STAGE_ID",
                    "DATE_CREATE",
                    "CLOSEDATE",
                    "OPPORTUNITY",
                    "UF_CRM_COMPANY_COUNTRY",
                ],
                "filter": {
                    "!STAGE_SEMANTIC_ID": [
                        "S",
                        "F",
                    ]
                },
                "order": {"DATE_CREATE": "DESC"},
            },
            limit=10,
            batch_size=10,
        )[:10]
        return render(request, "deals.html", {"deals": deals})
    except Exception as e:
        logger.error(e)
        return render(
            request, "error.html", {"error_message": f"Произошла ошибка: {str(e)}"}
        )
