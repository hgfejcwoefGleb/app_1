from django.shortcuts import render
from integration_utils.bitrix24.bitrix_user_auth.main_auth import main_auth
from .services.hierarchy_service import HierarchyService

@main_auth(on_cookies=True)
def employees_table(request):
    but = request.bitrix_user_token
    service = HierarchyService(but)
    hierarchy = service.make_flat_hierarchy()
    employees_with_ids = []
    for employee in hierarchy:
        employees_with_ids.append({
            'department': employee['department'],
            'employee': employee['employee'],
            'managers': employee.get('managers', []),
            'user_id': employee.get('user_id', 0)
        })

    context = {
        'employees': employees_with_ids,
    }
    return render(request, 'employees_table.html', context)
