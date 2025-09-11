from django.shortcuts import render, redirect, get_object_or_404
from .models import Technician, Ticket, Intervention, Designation, Client
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import login as auth_login, get_user_model
from django.contrib.auth import logout as auth_logout
from django.utils import timezone
from .models import Chauffeur, Bus
from django.views.decorators.csrf import csrf_exempt
from decimal import Decimal
import os
import datetime
from django.http import HttpResponse

from django.contrib import messages
from .models import Designation
from django.views.decorators.csrf import csrf_protect
from django.conf import settings
from django.contrib import messages
import datetime


def home(request):
    return render(request, 'ads/home.html')


@login_required
def admin_dashboard(request):
    sort = request.GET.get('sort')
    if sort == 'priority':
        tickets = Ticket.objects.all().order_by('-priority', '-created_at')
    elif sort == 'status':
        tickets = Ticket.objects.all().order_by('status', '-created_at')
    else:
        # 'created' or default
        tickets = Ticket.objects.all().order_by('-created_at')
    interventions = Intervention.objects.all().order_by('-created_at')
    technicians = Technician.objects.all()
    # quick counts for KPI
    total_tickets = tickets.count()
    open_tickets = tickets.filter(status='open').count()
    in_progress_tickets = tickets.filter(status='in_progress').count()
    done_tickets = tickets.filter(status='done').count()
    return render(request, 'ads/admin_dashboard.html', {
        'tickets': tickets,
        'interventions': interventions,
        'technicians': technicians,
        'total_tickets': total_tickets,
        'open_tickets': open_tickets,
        'in_progress_tickets': in_progress_tickets,
        'done_tickets': done_tickets,
    })


@login_required
def create_ticket(request):
    """Create a ticket from admin UI and assign technicians/priority/status."""
    technicians = Technician.objects.all()
    if request.method == 'POST':
        title = request.POST.get('title') or ''
        description = request.POST.get('description') or ''
        status = request.POST.get('status') or 'open'
        try:
            priority = int(request.POST.get('priority') or 2)
        except Exception:
            priority = 2

        ticket = Ticket.objects.create(title=title, description=description, status=status, priority=priority)

        assigned_ids = request.POST.getlist('assigned_technicians')
        if assigned_ids:
            techs = Technician.objects.filter(id__in=assigned_ids)
            ticket.assigned_technicians.set(techs)

        messages.success(request, 'Ticket créé')
        return redirect('ads:admin_dashboard')

    return render(request, 'ads/create_ticket.html', {'technicians': technicians})


@login_required
def clients_list(request):
    clients = Client.objects.all().order_by('-created_at')
    return render(request, 'ads/clients_list.html', {'clients': clients})


@login_required
@csrf_protect
def intervention_create(request):
    technicians = Technician.objects.all()
    # this view delegates to the detailed create_intervention handler for POST
    if request.method == 'POST':
        return redirect('ads:create_intervention')
    return render(request, 'ads/intervention_form.html', {'technicians': technicians})


def technician_view(request, tech_code=None):
    # Allow access when a technician_code is present in session even if
    # request.user.is_authenticated is False. This avoids redirect loops when
    # auth_login didn't create a Django sessionid (we keep a fallback session key).
    sess_code = request.session.get('technician_code')
    tech = None
    if sess_code:
        tech = Technician.objects.filter(code=sess_code).first()

    if not tech:
        # Not authenticated as technician yet
        return redirect('ads:technician_login')

    tickets = Ticket.objects.all().order_by('-created_at')
    return render(request, 'ads/technician_view.html', {'technician': tech, 'tickets': tickets})


@csrf_protect
def technician_login(request):
    # dedicated login page for technicians (name + code)
    print(f"[DEBUG] technician_login called: method={request.method} path={request.path}")

    # QUICK LOGIN (dev-friendly): allow GET ?code=XXXX to authenticate and create a Django session.
    # This is a simple, pragmatic fallback so you can open the technician space from a browser
    # without having to POST via terminal. Keep for development only.
    if request.method == 'GET' and request.GET.get('code'):
        code = (request.GET.get('code') or '').strip()
        if code:
            tech = Technician.objects.filter(code=code).first()
            if tech:
                try:
                    from django.contrib.auth import authenticate
                    username = f"tech_{tech.id}"
                    user = authenticate(request, username=username, password=code)
                    if user:
                        auth_login(request, user)
                        request.session['technician_code'] = tech.code
                        try:
                            request.session.save()
                        except Exception:
                            pass
                        messages.success(request, 'Authentification réussie (connexion rapide)')
                        tickets = Ticket.objects.all().order_by('-created_at')
                        return render(request, 'ads/technician_view.html', {'technician': tech, 'tickets': tickets})
                except Exception:
                    # fallback: set session key even if authenticate failed
                    request.session['technician_code'] = tech.code
                    try:
                        request.session.save()
                    except Exception:
                        pass
                    messages.success(request, 'Authentification réussie (connexion rapide, fallback)')
                    tickets = Ticket.objects.all().order_by('-created_at')
                    return render(request, 'ads/technician_view.html', {'technician': tech, 'tickets': tickets})

    # If the user already has a Django session and a valid technician_code, go to technician view
    if request.method == 'GET' and request.user.is_authenticated:
        sess_code = request.session.get('technician_code')
        if sess_code:
            tech = Technician.objects.filter(code=sess_code).first()
            if tech:
                return redirect('ads:technician_view', tech_code=tech.code)

    if request.method == 'POST':
        # accept by code only
        code = (request.POST.get('code') or '').strip()
        print(f"[DEBUG] technician_login POST data: code={code!r}")
        if not code:
            messages.error(request, 'Veuillez fournir le code du technicien')
            return render(request, 'ads/technician_login.html')

        tech = Technician.objects.filter(code=code).first()
        if tech:
            # authenticate against the Django user created for this technician
            try:
                from django.contrib.auth import authenticate
                username = f"tech_{tech.id}"
                user = authenticate(request, username=username, password=code)
                if user:
                    auth_login(request, user)
                    request.session['technician_code'] = tech.code
                else:
                    # fallback: set session key so template shows debug
                    request.session['technician_code'] = tech.code
            except Exception:
                try:
                    request.session.save()
                except Exception:
                    pass
            messages.success(request, 'Authentification réussie')
            print(f"[DEBUG] technician_login success: tech_id={tech.id} code={tech.code}")
            try:
                fn = os.path.join(settings.BASE_DIR, 'technician_debug.log')
                with open(fn, 'a', encoding='utf-8') as fh:
                    fh.write(f"{datetime.datetime.utcnow().isoformat()} SUCCESS tech_id={tech.id} code={tech.code}\n")
            except Exception:
                pass
            tickets = Ticket.objects.all().order_by('-created_at')
            return render(request, 'ads/technician_view.html', {'technician': tech, 'tickets': tickets})

        debug_info = f"FAILED no_technician_with_code={code!r}"
        try:
            fn = os.path.join(settings.BASE_DIR, 'technician_debug.log')
            with open(fn, 'a', encoding='utf-8') as fh:
                fh.write(f"{datetime.datetime.utcnow().isoformat()} {debug_info}\n")
        except Exception:
            pass
        print(f"[DEBUG] technician_login failed: {debug_info}")
        return render(request, 'ads/technician_login.html', {'debug_info': debug_info})

    return render(request, 'ads/technician_login.html')


def technician_logout(request):
    print(f"[DEBUG] technician_logout called: method={request.method} path={request.path}")
    # If a Django user session exists, log it out to clear sessionid cookie
    if request.user.is_authenticated:
        try:
            auth_logout(request)
        except Exception:
            pass
    request.session.pop('technician_code', None)
    messages.info(request, "Déconnecté de l'espace technicien")
    return redirect('ads:technician_login')


@csrf_exempt
def technician_login_code(request):
    """Quick login by code for debugging or simple access.
    Usage: GET /technician/login/code/?code=973338
    This will set request.session['technician_code'] and redirect to technician_view.
    """
    code = (request.GET.get('code') or request.POST.get('code') or '').strip()
    if not code:
        return HttpResponse("Provide code via ?code=...", status=400)

    tech = Technician.objects.filter(code=code).first()
    if not tech:
        return HttpResponse("No technician found for provided code", status=404)

    # set session and authenticate via backend for a proper Django session
    request.session['technician_code'] = tech.code
    try:
        from django.contrib.auth import authenticate
        user = authenticate(request, technician_id=tech.id)
        if user:
            auth_login(request, user)
        else:
            try:
                request.session.save()
            except Exception:
                pass
    except Exception:
        try:
            request.session.save()
        except Exception:
            pass

    return redirect('ads:technician_view', tech_code=tech.code)


def technician_enter(request, code):
    """Very simple browser-friendly entry point: visit /technician/enter/<code>/
    This will create/ensure a Django user tech_<id> with password equal to the code,
    authenticate and call auth_login to produce a sessionid cookie, then render
    the technician view directly. Intended for development/simple access only.
    """
    code = (code or '').strip()
    if not code:
        return HttpResponse('Code required', status=400)

    tech = Technician.objects.filter(code=code).first()
    if not tech:
        return HttpResponse('Technician not found', status=404)

    # ensure Django User exists and password = code
    User = get_user_model()
    username = f"tech_{tech.id}"
    user, created = User.objects.get_or_create(username=username, defaults={
        'first_name': tech.first_name or '',
        'last_name': tech.last_name or '',
        'email': tech.email or ''
    })
    try:
        user.set_password(code)
        user.save()
    except Exception:
        pass

    # authenticate and login to ensure Django emits sessionid
    try:
        from django.contrib.auth import authenticate
        user = authenticate(request, username=username, password=code)
        if user:
            auth_login(request, user)
            request.session['technician_code'] = tech.code
            try:
                request.session.save()
            except Exception:
                pass
            tickets = Ticket.objects.all().order_by('-created_at')
            return render(request, 'ads/technician_view.html', {'technician': tech, 'tickets': tickets})
    except Exception:
        pass

    # fallback: set session key and render view
    request.session['technician_code'] = tech.code
    try:
        request.session.save()
    except Exception:
        pass
    tickets = Ticket.objects.all().order_by('-created_at')
    return render(request, 'ads/technician_view.html', {'technician': tech, 'tickets': tickets})


def logout_view(request):
    """logout that accepts GET and POST to avoid Method Not Allowed in some clients."""
    print(f"[DEBUG] logout_view called: method={request.method} path={request.path}")
    if request.method not in ('GET', 'POST', 'HEAD', 'OPTIONS'):
        from django.http import HttpResponseNotAllowed
        return HttpResponseNotAllowed(['GET', 'POST'])
    # perform logout
    auth_logout(request)
    messages.info(request, 'Vous êtes déconnecté')
    # prefer next param or fallback to home
    next_url = request.GET.get('next') or request.POST.get('next') or '/'
    return redirect(next_url)


@csrf_protect
def client_login(request):
    """Simple client login: by email or contact_name. Stores session['client_id']."""
    print(f"[DEBUG] client_login called: method={request.method} path={request.path}")
    if request.method == 'POST':
        email = (request.POST.get('email') or '').strip()
        name = (request.POST.get('contact_name') or '').strip()
        print(f"[DEBUG] client_login POST data: email={email!r} name={name!r}")
        if not email and not name:
            messages.error(request, 'Veuillez fournir l\'email ou le nom du contact')
            return render(request, 'ads/client_login.html')

        candidates = Client.objects.none()
        if email:
            candidates = Client.objects.filter(email__iexact=email)

        # fallback to contact_name matching when email not provided or not found
        if not candidates.exists() and name:
            # try exact match first
            candidates = Client.objects.filter(contact_name__iexact=name)
            if not candidates.exists():
                # try contains (more tolerant)
                candidates = Client.objects.filter(contact_name__icontains=name)

        if candidates.exists():
            client = candidates.first()
            request.session['client_id'] = client.id
            try:
                request.session.save()
            except Exception:
                pass
            messages.success(request, 'Authentification client réussie')
            print(f"[DEBUG] client_login success: client_id={client.id} email={client.email!r}")
            # write durable log
            try:
                fn = os.path.join(os.path.dirname(__file__), '..', 'client_debug.log')
                with open(fn, 'a', encoding='utf-8') as fh:
                    fh.write(f"{datetime.datetime.utcnow().isoformat()} SUCCESS client_id={client.id} email={client.email!r} name_in={name!r}\n")
            except Exception:
                pass
            return redirect('ads:client_view', client_id=client.id)

        # failed
        cand_count = candidates.count() if 'candidates' in locals() else 0
        debug_info = f"FAILED candidates={cand_count} email_in={email!r} name_in={name!r}"
        try:
            fn = os.path.join(os.path.dirname(__file__), '..', 'client_debug.log')
            with open(fn, 'a', encoding='utf-8') as fh:
                fh.write(f"{datetime.datetime.utcnow().isoformat()} {debug_info}\n")
        except Exception:
            pass
        print(f"[DEBUG] client_login failed: {debug_info}")
        return render(request, 'ads/client_login.html', {'debug_info': debug_info})

    return render(request, 'ads/client_login.html')


def client_view(request, client_id=None):
    sess_id = request.session.get('client_id')
    client = None
    if sess_id:
        client = Client.objects.filter(id=sess_id).first()

    if not client:
        # not authenticated
        return render(request, 'ads/client_login.html')

    interventions = client.interventions.all().order_by('-created_at')
    return render(request, 'ads/client_view.html', {'client': client, 'interventions': interventions})


def client_logout(request):
    print(f"[DEBUG] client_logout called: method={request.method} path={request.path}")
    request.session.pop('client_id', None)
    messages.info(request, "Déconnecté de l'espace client")
    return redirect('ads:client_login')


def technician_ticket_update_status(request, ticket_id):
    """Allow authenticated technician to update status of a ticket.
    Uses manual checks rather than @login_required to avoid redirect loops.
    """
    # Manual auth check
    if not request.user.is_authenticated:
        messages.error(request, 'Authentification requise')
        return redirect('ads:technician_login')

    sess_code = request.session.get('technician_code')
    tech = Technician.objects.filter(code=sess_code).first() if sess_code else None
    if not tech:
        messages.error(request, 'Authentification requise')
        return redirect('ads:technician_login')

    ticket = Ticket.objects.filter(id=ticket_id).first()
    if not ticket:
        messages.error(request, 'Ticket non trouvé')
        return redirect('ads:technician_view', tech_code=tech.code if tech else '')

    # ensure the technician is assigned to this ticket
    if tech not in ticket.assigned_technicians.all():
        messages.error(request, 'Vous n\'êtes pas assigné à ce ticket')
        return redirect('ads:technician_view', tech_code=tech.code)

    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status not in ('open', 'in_progress', 'done'):
            messages.error(request, 'Statut invalide')
            return redirect('ads:technician_view', tech_code=tech.code)
        ticket.status = new_status
        ticket.save()
        messages.success(request, f"Statut du ticket #{ticket.id} mis à jour en {new_status}")
    return redirect('ads:technician_view', tech_code=tech.code)


@login_required
def edit_ticket(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)
    if request.method == 'POST':
        ticket.title = request.POST.get('title', ticket.title)
        ticket.description = request.POST.get('description', ticket.description)
        ticket.status = request.POST.get('status', ticket.status)
        # update priority if provided
        try:
            pr = int(request.POST.get('priority', ticket.priority))
            if pr in (1, 2, 3):
                ticket.priority = pr
        except Exception:
            pass
        # single assigned_to kept for backward compatibility
        assigned_id = request.POST.get('assigned_to')
        ticket.assigned_to = Technician.objects.filter(id=assigned_id).first() if assigned_id else None
        # multiple assigned technicians
        assigned_ids = request.POST.getlist('assigned_technicians')
        ticket.save()
        if assigned_ids:
            techs = Technician.objects.filter(id__in=assigned_ids)
            ticket.assigned_technicians.set(techs)
        else:
            ticket.assigned_technicians.clear()
        ticket.save()
        messages.success(request, 'Ticket mis à jour')
        return redirect('ads:admin_dashboard')

    technicians = Technician.objects.all()
    return render(request, 'ads/edit_ticket.html', {'ticket': ticket, 'technicians': technicians})


@login_required
def delete_ticket(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)
    if request.method == 'POST':
        ticket.delete()
        messages.success(request, 'Ticket supprimé')
        return redirect('ads:admin_dashboard')
    return render(request, 'ads/confirm_delete.html', {'object': ticket, 'type': 'ticket'})


@login_required
def create_intervention(request):
    technicians = Technician.objects.all()
    clients = Client.objects.all()
    if request.method == 'POST':
        # collect basic fields
        tech_id = request.POST.get('technician') or None
        tech = Technician.objects.filter(id=tech_id).first() if tech_id else None
        date = request.POST.get('date')
        start_date = request.POST.get('start_date') or None
        end_date = request.POST.get('end_date') or None
        description = request.POST.get('description', '')
        client_id = request.POST.get('client') or None
        client = Client.objects.filter(id=client_id).first() if client_id else None

        inter = Intervention.objects.create(
            created_by=request.user,
            technician=tech,
            client=client,
            date=date or timezone.now().date(),
            start_date=start_date or None,
            end_date=end_date or None,
            description=description,
        )

        # designations arrays
        names = request.POST.getlist('designation_name')
        unit_prices = request.POST.getlist('designation_unit_price')
        quantities = request.POST.getlist('designation_quantity')
        for i, name in enumerate(names):
            if not name:
                continue
            try:
                price = float(unit_prices[i]) if i < len(unit_prices) and unit_prices[i] else 0
            except Exception:
                price = 0
            try:
                qty = int(quantities[i]) if i < len(quantities) and quantities[i] else 1
            except Exception:
                qty = 1
            Designation.objects.create(intervention=inter, name=name, unit_price=price, quantity=qty)

        messages.success(request, 'Intervention créée avec succès')
        return redirect('ads:admin_dashboard')

    return render(request, 'ads/intervention_form.html', {'technicians': technicians, 'clients': clients})


@login_required
def chauffeurs_list(request):
    qs = Chauffeur.objects.all().order_by('-created_at')
    return render(request, 'ads/chauffeurs_list.html', {'chauffeurs': qs})


@login_required
def buses_list(request):
    qs = Bus.objects.all().order_by('-created_at')
    chauffeurs = Chauffeur.objects.all()
    return render(request, 'ads/buses_list.html', {'buses': qs, 'chauffeurs': chauffeurs})


@login_required
def create_chauffeur(request):
    if request.method == 'POST':
        Chauffeur.objects.create(
            first_name=request.POST.get('first_name',''),
            last_name=request.POST.get('last_name',''),
            phone=request.POST.get('phone',''),
            email=request.POST.get('email',''),
            license_number=request.POST.get('license_number','')
        )
        messages.success(request, 'Chauffeur créé')
        return redirect('ads:chauffeurs_list')
    return render(request, 'ads/create_chauffeur.html')


@login_required
def create_bus(request):
    chauffeurs = Chauffeur.objects.all()
    if request.method == 'POST':
        Bus.objects.create(
            registration=request.POST.get('registration',''),
            model=request.POST.get('model',''),
            capacity=int(request.POST.get('capacity') or 0),
            chauffeur=Chauffeur.objects.filter(id=request.POST.get('chauffeur')).first()
        )
        messages.success(request, 'Bus créé')
        return redirect('ads:buses_list')
    return render(request, 'ads/create_bus.html', {'chauffeurs': chauffeurs})


@login_required
def create_client(request):
    from .models import Client
    if request.method == 'POST':
        Client.objects.create(
            client_type=request.POST.get('client_type','particulier'),
            company_name=request.POST.get('company_name',''),
            contact_name=request.POST.get('contact_name',''),
            email=request.POST.get('email',''),
            phone=request.POST.get('phone',''),
            address=request.POST.get('address',''),
            postal_code=request.POST.get('postal_code',''),
            city=request.POST.get('city','')
        )
        messages.success(request, 'Client créé avec succès')
        return redirect('ads:admin_dashboard')
    return render(request, 'ads/client_form.html')


@login_required
def create_technician(request):
    if request.method == 'POST':
        fname = request.POST.get('first_name','').strip()
        lname = request.POST.get('last_name','').strip()
        email = request.POST.get('email','').strip()
        domain = request.POST.get('domain','').strip()
        years = int(request.POST.get('years_experience') or 0)

        # generate a short numeric code (6 digits) unique
        import random
        code = None
        for _ in range(10):
            candidate = f"{random.randint(100000,999999)}"
            if not Technician.objects.filter(code=candidate).exists():
                code = candidate
                break
        if not code:
            code = f"{random.randint(100000,999999)}"

        t = Technician.objects.create(
            first_name=fname,
            last_name=lname,
            email=email or None,
            domain=domain,
            years_experience=years,
            code=code
        )

        # create a corresponding Django User for this technician
        try:
            from django.contrib.auth import get_user_model
            User = get_user_model()
            uname = f"tech_{t.id}"
            user = User.objects.create_user(username=uname, email=email or '')
            # set the technician code as the Django user password
            user.set_password(code)
            user.save()
        except Exception:
            pass

        messages.success(request, f"Technicien créé — code d'accès : {code}")
        return redirect('ads:admin_dashboard')

    return render(request, 'ads/create_technician.html')
