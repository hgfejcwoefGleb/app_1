from django.shortcuts import render
from datetime import datetime
from django.utils.timezone import make_aware

from integration_utils.its_utils.app_get_params import get_params_from_sources

from integration_utils.bitrix24.models import BitrixUser


from integration_utils.bitrix24.bitrix_user_auth.main_auth import main_auth

from django.conf import settings

@main_auth(on_cookies=True)
def show_deals_funcs(request):
    app_settings = settings.APP_SETTINGS
    return render(request, 'deals_page.html', locals())

@main_auth(on_cookies=True)
@get_params_from_sources
def export_deals(request):
    """Функция для получения последних 10 активных сделок"""
    but = BitrixUser.objects.filter(is_admin=True, user_is_active=True).first().bitrix_user_token
    deals = but.call_list_method('crm.deal.list', {
        "select": ['ID', 'TITLE', 'STAGE_ID', 'DATE_CREATE','CLOSEDATE', 'OPPORTUNITY'],
        "filter": {'!STAGE_ID': ['WON', '>LOSE', 'APOLOGY']},
        'order': {'DATE_CREATE': 'DESC'}
        }, limit=10)

    return render(request, 'deals.html', {'deals': deals})

@main_auth(on_cookies=True)
def reload_start(request):
    app_settings = settings.APP_SETTINGS
    user_first_name = request.bitrix_user.first_name
    user_last_name = request.bitrix_user.last_name
    return render(request, 'start_page.html', locals())