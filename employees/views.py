from django.shortcuts import render
from integration_utils.bitrix24.bitrix_user_auth.main_auth import main_auth
from .services.hierarchy_service import HierarchyService

@main_auth(on_cookies=True)
def employees_table(request):
    but = request.bitrix_user_token
    service = HierarchyService(but)
    hierarchy = service.build_hierarchy()
    return render(request, 'employees_table.html', {'departments': hierarchy})