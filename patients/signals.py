from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
from .models import Patient, Admission

User = settings.AUTH_USER_MODEL

@receiver(post_save, sender=User)
def create_patient_profile(sender, instance, created, **kwargs):
    if created and instance.role == 'patient':
        Patient.objects.create(user=instance)

@receiver(post_save, sender=Admission)
def update_bed_status(sender, instance, created, **kwargs):
    if instance.bed:
        if instance.status == 'Admitted':
            instance.bed.is_occupied = True
            instance.bed.patient = instance.patient
            instance.bed.save()
        elif instance.status == 'Discharged':
            instance.bed.is_occupied = False
            instance.bed.patient = None
            instance.bed.save()