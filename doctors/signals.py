from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
from .models import Doctor

User = settings.AUTH_USER_MODEL

@receiver(post_save, sender=User)
def create_doctor_profile(sender, instance, created, **kwargs):
    if created and instance.role == 'doctor':
        Doctor.objects.create(user=instance, specialization="General", experience=0, consultation_fee=0)