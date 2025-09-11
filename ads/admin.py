from django.contrib import admin
from .models import Technician, Intervention, Designation, Ticket

class DesignationInline(admin.TabularInline):
    model = Designation
    extra = 1


@admin.register(Intervention)
class InterventionAdmin(admin.ModelAdmin):
    list_display = ('id', 'date', 'technician', 'created_by')
    inlines = [DesignationInline]


@admin.register(Technician)
class TechnicianAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'last_name', 'email', 'code')


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'assigned_to', 'status', 'created_at')


from .models import Chauffeur, Bus

from .models import Client


@admin.register(Chauffeur)
class ChauffeurAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'last_name', 'phone', 'license_number')


@admin.register(Bus)
class BusAdmin(admin.ModelAdmin):
    list_display = ('registration', 'model', 'capacity', 'chauffeur')


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('company_name', 'contact_name', 'email', 'phone', 'city')
