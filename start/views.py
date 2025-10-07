import logging

from django.shortcuts import render
from integration_utils.bitrix24.bitrix_user_auth.main_auth import main_auth
from utils import _get_user_context

logger = logging.getLogger(__name__)


@main_auth(on_start=True, set_cookie=True)
def start(request):
    try:
        context = _get_user_context(request)
        return render(request, "start_page.html", context)
    except Exception as e:
        logger.error(e)
        return render(
            request, "error.html", {"error_message": f"Произошла ошибка: {str(e)}"}
        )


@main_auth(on_cookies=True)
def reload_start(request):
    try:
        context = _get_user_context(request)
        return render(request, "start_page.html", context)
    except Exception as e:
        logger.error(e)
        return render(
            request, "error.html", {"error_message": f"Произошла ошибка: {str(e)}"}
        )
