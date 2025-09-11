from django.core.management.base import BaseCommand
from ads.models import Technician, Ticket, Intervention
from django.contrib.auth.models import User
import datetime
import uuid


class Command(BaseCommand):
    help = 'Create sample technician, tickets and interventions'

    def handle(self, *args, **options):
        user, _ = User.objects.get_or_create(username='admin')
        tech, created = Technician.objects.get_or_create(first_name='John', last_name='Doe', defaults={'code': 'testcode'})
        # ensure token and code
        try:
            tech.ensure_token()
        except Exception:
            # if ensure_token not present or fails, generate manually
            if not tech.api_token:
                tech.api_token = uuid.uuid4().hex
                tech.save(update_fields=['api_token'])
        inter = Intervention.objects.create(created_by=user, technician=tech, date=datetime.date.today())
        Ticket.objects.create(title='Test ticket 1', description='Ticket de test', intervention=inter, assigned_to=tech)
        Ticket.objects.create(title='Test ticket 2', description='Ticket de test 2')
        self.stdout.write(self.style.SUCCESS('Sample data created. Technician code=%s token=%s' % (tech.code, tech.api_token)))
