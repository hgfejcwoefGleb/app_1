from django.urls import path
from .views import employees_table

urlpatterns = [
    path("employees_table/", employees_table, name="employees_table"),
]