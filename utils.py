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

def _log_error(request, method_name, error, logger):
    """Утилита для логирования ошибок"""
    logger.error(
        f"Ошибка в {method_name}: {str(error)}",
        exc_info=True,
        extra={
            'user': getattr(request, 'user__username', 'anonymous'),
            'path': getattr(request, 'path', ''),
            'method': getattr(request, 'method', '')
        }
    )

