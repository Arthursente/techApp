from django.contrib import admin
from django.urls import path, include
from ads import views as ads_views

urlpatterns = [
    # App dashboard mapped to /admin/ (requires login)
    path('admin/', ads_views.admin_dashboard, name='app_admin_dashboard'),
    # Django admin moved to /django-admin/ to avoid clash
    path('django-admin/', admin.site.urls),
    path('', include('ads.urls')),
]
