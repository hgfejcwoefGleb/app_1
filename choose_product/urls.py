from django.urls import path
from .views import show_choose_product_page, public_product_page

urlpatterns = [
    path("show_choose_product_page/", show_choose_product_page, name="show_choose_product_page"),
    path('product/<uuid:token>/', public_product_page, name="public_product_page"),
]