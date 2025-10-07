from django.urls import path

from .views import export_deals, show_deals_funcs

urlpatterns = [
    path("show_deals_funcs/", show_deals_funcs, name="show_deals_funcs"),
    path("export_deals/", export_deals, name="export_deals"),
]
