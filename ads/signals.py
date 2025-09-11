from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Technician
import uuid


@receiver(post_save, sender=Technician)
def ensure_code_and_token(sender, instance: Technician, created, **kwargs):
    changed = False
    if created and not instance.code:
        instance.code = uuid.uuid4().hex[:8]
        changed = True
    if created and not instance.api_token:
        instance.api_token = uuid.uuid4().hex
        changed = True
    if changed:
        instance.save()
