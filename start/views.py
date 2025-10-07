from django.shortcuts import render


from integration_utils.bitrix24.bitrix_user_auth.main_auth import main_auth

from django.conf import settings

@main_auth(on_start=True, set_cookie=True)
def start(request):
    app_settings = settings.APP_SETTINGS
    user_first_name = request.bitrix_user.first_name
    user_last_name = request.bitrix_user.last_name
    return render(request, 'start_page.html', locals())

