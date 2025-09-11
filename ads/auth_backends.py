from django.contrib.auth import get_user_model
from .models import Technician


class TechnicianCodeBackend:
    """Authentication backend that authenticates a technician by id (used internally).

    The authenticate() method accepts keyword arg `technician_id` and returns a
    Django User object named `tech_<id>` (created if missing). This allows using
    Django's standard login() to create a proper session cookie.
    """
    def authenticate(self, request, technician_id=None, **kwargs):
        # support two modes: authenticate(technician_id=...) or authenticate(code=...)
        code = kwargs.get('code')
        try:
            if technician_id:
                tech = Technician.objects.filter(id=technician_id).first()
            elif code:
                tech = Technician.objects.filter(code=code).first()
            else:
                return None
            if not tech:
                return None
            User = get_user_model()
            username = f"tech_{tech.id}"
            user, _ = User.objects.get_or_create(username=username, defaults={
                'first_name': tech.first_name or '',
                'last_name': tech.last_name or '',
                'email': tech.email or ''
            })
            if not user.has_usable_password():
                user.set_unusable_password()
                user.save()
            return user
        except Exception:
            return None

    def get_user(self, user_id):
        User = get_user_model()
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None
