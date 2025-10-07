from django.urls import path

from .views import show_deals_funcs, export_deals, reload_start

urlpatterns = [
    path('show_deals_funcs/', show_deals_funcs, name='show_deals_funcs'),
    path('export_deals/', export_deals, name='export_deals'),
    path('', reload_start, name='reload_start'),
]