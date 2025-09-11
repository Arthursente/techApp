from django.test import TestCase, Client
from django.contrib.auth.models import User
from ads.models import Ticket, Technician


class EditTicketTest(TestCase):
    def setUp(self):
        # create admin user
        self.user = User.objects.create_superuser(username='testadmin', email='a@a.com', password='pass')
        self.client = Client()
        # create a sample ticket
        self.ticket = Ticket.objects.create(title='Original', description='Orig', status='open')

    def test_edit_ticket_post(self):
        self.client.login(username='testadmin', password='pass')
        resp = self.client.post(f'/admin/tickets/{self.ticket.id}/edit/', {
            'title': 'Edited',
            'description': 'Edited desc',
            'status': 'done'
        }, follow=True)
        self.assertEqual(resp.status_code, 200)
        t = Ticket.objects.get(id=self.ticket.id)
        self.assertEqual(t.title, 'Edited')
        self.assertEqual(t.status, 'done')
