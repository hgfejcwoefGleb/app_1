from django.urls import path

from .views import employees_table, generate_calls

urlpatterns = [
    path("employees_table/", employees_table, name="employees_table"),
    path("generate_calls/", generate_calls, name="generate_calls"),
]
