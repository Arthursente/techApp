from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'appli_ads.settings')
django.setup()

from ads.models import Technician, Ticket

app = FastAPI(title='Appli ADS API')


class LoginRequest(BaseModel):
    code: str


class TicketOut(BaseModel):
    id: int
    title: str
    description: str
    status: str


@app.post('/api/technician/login')
def tech_login(req: LoginRequest):
    try:
        tech = Technician.objects.get(code=req.code)
    except Technician.DoesNotExist:
        raise HTTPException(status_code=401, detail='Code invalide')
    return {'code': tech.code, 'api_token': tech.api_token}


@app.get('/api/tickets', response_model=List[TicketOut])
def list_tickets():
    qs = Ticket.objects.all().order_by('-created_at')[:100]
    return [{'id': t.id, 'title': t.title, 'description': t.description, 'status': t.status} for t in qs]


class StatusUpdate(BaseModel):
    api_token: str
    status: str


@app.post('/api/tickets/{ticket_id}/status')
def update_ticket_status(ticket_id: int, body: StatusUpdate):
    try:
        tech = Technician.objects.get(api_token=body.api_token)
    except Technician.DoesNotExist:
        raise HTTPException(status_code=401, detail='Token invalide')
    try:
        ticket = Ticket.objects.get(id=ticket_id)
    except Ticket.DoesNotExist:
        raise HTTPException(status_code=404, detail='Ticket introuvable')
    if body.status not in dict(Ticket.STATUS_CHOICES):
        raise HTTPException(status_code=400, detail='Statut invalide')
    ticket.status = body.status
    ticket.assigned_to = tech
    ticket.save()
    return {'id': ticket.id, 'status': ticket.status}

