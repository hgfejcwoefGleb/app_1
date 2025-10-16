"""
URL configuration for app_1 project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import_services:  from my_app import_services views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import_services:  from other_app.views import_services Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import_services include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import include, path
from start.views import reload_start, start

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", start),
    path("deals/", include("deals.urls")),
    path("add_deal/", include("add_deal.urls")),
    path("reload_start/", reload_start, name="reload_start"),
    path("choose_product/", include("choose_product.urls")),
    path("employees/", include("employees.urls")),
    path("map/", include("map.urls")),
    path("contacts/", include("contacts.urls")),
]
