from django.db import models
from django.contrib.auth.models import User
import uuid

class Technician(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(blank=True, null=True)
    domain = models.CharField(max_length=150, blank=True)
    years_experience = models.PositiveIntegerField(default=0)
    code = models.CharField(max_length=64, unique=True)
    api_token = models.CharField(max_length=64, unique=True, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.code})"

    def ensure_token(self):
        if not self.api_token:
            self.api_token = uuid.uuid4().hex
            self.save(update_fields=['api_token'])


class Intervention(models.Model):
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    technician = models.ForeignKey(Technician, on_delete=models.SET_NULL, null=True, blank=True)
    client = models.ForeignKey('Client', on_delete=models.SET_NULL, null=True, blank=True, related_name='interventions')
    date = models.DateField()
    start_date = models.DateTimeField(null=True, blank=True)
    end_date = models.DateTimeField(null=True, blank=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Intervention {self.id} - {self.date}"


class Designation(models.Model):
    intervention = models.ForeignKey(Intervention, related_name='designations', on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)

    @property
    def total_price(self):
        return self.unit_price * self.quantity

    def __str__(self):
        return f"{self.name} ({self.quantity} x {self.unit_price})"


class Ticket(models.Model):
    STATUS_CHOICES = [
        ('open', 'Ouvert'),
        ('in_progress', 'En cours'),
    ('done', 'Terminé'),
    ('closed', 'Fermé'),
    ]
    PRIORITY_CHOICES = [
        (3, 'Haute'),
        (2, 'Moyenne'),
        (1, 'Basse'),
    ]
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    intervention = models.ForeignKey(Intervention, null=True, blank=True, on_delete=models.SET_NULL)
    assigned_to = models.ForeignKey(Technician, null=True, blank=True, on_delete=models.SET_NULL)
    assigned_technicians = models.ManyToManyField(Technician, related_name='assigned_tickets', blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    priority = models.PositiveSmallIntegerField(choices=PRIORITY_CHOICES, default=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Ticket {self.id} - {self.title} ({self.get_status_display()})"


class Chauffeur(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True, null=True)
    license_number = models.CharField(max_length=50, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Bus(models.Model):
    registration = models.CharField(max_length=50, unique=True)
    model = models.CharField(max_length=100, blank=True)
    capacity = models.PositiveIntegerField(default=0)
    chauffeur = models.ForeignKey(Chauffeur, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.registration} ({self.model})"


class Client(models.Model):
    CLIENT_TYPE_CHOICES = [
        ('particulier', 'Particulier'),
        ('entreprise', 'Entreprise'),
    ]
    client_type = models.CharField(max_length=20, choices=CLIENT_TYPE_CHOICES, default='particulier')
    company_name = models.CharField(max_length=200)
    contact_name = models.CharField(max_length=200, blank=True)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=40, blank=True)
    address = models.TextField(blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    city = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        if self.client_type == 'particulier':
            return f"Particulier: {self.contact_name or self.company_name}"
        return f"{self.company_name} ({self.contact_name})"
