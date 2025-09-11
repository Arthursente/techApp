from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

app_name = 'ads'

urlpatterns = [
    path('', views.home, name='home'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/intervention/new/', views.create_intervention, name='create_intervention'),
    path('admin/tickets/new/', views.create_ticket, name='create_ticket'),
    path('admin/clients/', views.clients_list, name='clients_list'),
    path('technician/<str:tech_code>/', views.technician_view, name='technician_view'),
    path('technician/', views.technician_view, name='technician'),
    path('technician/login/', views.technician_login, name='technician_login'),
    path('technician/login/code/', views.technician_login_code, name='technician_login_code'),
    path('technician/enter/<str:code>/', views.technician_enter, name='technician_enter'),
    path('technician/logout/', views.technician_logout, name='technician_logout'),
    path('technician/ticket/<int:ticket_id>/status/', views.technician_ticket_update_status, name='technician_ticket_update_status'),
    path('technician/intervention/new/', views.technician_create_intervention, name='technician_create_intervention'),
    path('client/login/', views.client_login, name='client_login'),
    path('client/<int:client_id>/', views.client_view, name='client_view'),
    path('client/logout/', views.client_logout, name='client_logout'),
    path('accounts/login/', auth_views.LoginView.as_view(template_name='ads/login.html'), name='login'),
    path('accounts/logout/', views.logout_view, name='logout'),
    path('admin/chauffeurs/', views.chauffeurs_list, name='chauffeurs_list'),
    path('admin/chauffeurs/new/', views.create_chauffeur, name='create_chauffeur'),
    path('admin/buses/', views.buses_list, name='buses_list'),
    path('admin/buses/new/', views.create_bus, name='create_bus'),
    path('admin/clients/new/', views.create_client, name='create_client'),
    path('admin/technicians/new/', views.create_technician, name='create_technician'),
    path('admin/tickets/<int:ticket_id>/edit/', views.edit_ticket, name='edit_ticket'),
    path('admin/tickets/<int:ticket_id>/delete/', views.delete_ticket, name='delete_ticket'),
]
