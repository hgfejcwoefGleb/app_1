from django.conf import settings


def _get_user_context(request):
    app_settings = settings.APP_SETTINGS
    user_first_name = request.bitrix_user.first_name
    user_last_name = request.bitrix_user.last_name
    return {
        "app_settings": app_settings,
        "user_first_name": user_first_name,
        "user_last_name": user_last_name,
    }
