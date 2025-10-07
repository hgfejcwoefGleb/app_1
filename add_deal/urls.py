from django.urls import path

from .views import create_deal

urlpatterns = [
    path("create_deal/", create_deal, name="create_deal"),
]
