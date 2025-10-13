from django.urls import path

from .views import company_map, get_companies

urlpatterns = [
    path("get_companies/", get_companies, name="get_companies"),
    path("company_map/", company_map, name="company_map"),
]
