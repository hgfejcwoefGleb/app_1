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

def binary_search_comp(sorted_list, target):
    low = 0
    high = len(sorted_list) - 1

    while low <= high:
        mid = (low + high) // 2
        mid_value = sorted_list[mid]

        if mid_value['TITLE'] == target:
            return mid
        elif mid_value["TITLE"] < target:
            low = mid + 1
        else:
            high = mid - 1

    return -1

