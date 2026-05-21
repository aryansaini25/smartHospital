import uuid
from django.db import models
from django.core.exceptions import ValidationError
from django.conf import settings
from patients.models import Patient
from doctors.models import Doctor

User = settings.AUTH_USER_MODEL

class Appointment(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    )
    TYPE_CHOICES = (
        ('Regular', 'Regular'),
        ('Follow-up', 'Follow-up'),
        ('Emergency', 'Emergency'),
    )

    appointment_id = models.CharField(max_length=20, unique=True, blank=True, null=True)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='appointments')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='appointments')

    date = models.DateField()
    time = models.TimeField()

    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    appointment_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='Regular')
    priority_level = models.IntegerField(default=0, help_text="0=Normal, 1=Urgent, 2=Emergency")
    reminder_sent = models.BooleanField(default=False)
    notes = models.TextField(blank=True, null=True)

    def clean(self):
        # Prevent double-booking for the same doctor at the same time and date
        if self.status not in ['cancelled', 'completed']:
            conflicts = Appointment.objects.filter(
                doctor=self.doctor, date=self.date, time=self.time
            ).exclude(status__in=['cancelled', 'completed']).exclude(pk=self.pk)
            if conflicts.exists():
                raise ValidationError("This time slot is already booked for this doctor.")

    def save(self, *args, **kwargs):
        self.clean()
        if not self.appointment_id:
            self.appointment_id = f"APT-{uuid.uuid4().hex[:8].upper()}"
        # Auto-set priority based on type
        if self.appointment_type == 'Emergency':
            self.priority_level = 2
        elif self.appointment_type == 'Follow-up' and self.priority_level == 0:
            self.priority_level = 1
            
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.patient.user.username} -> {self.doctor.user.username} ({self.date} {self.time})"

class QueueToken(models.Model):
    STATUS_CHOICES = (
        ('Waiting', 'Waiting'),
        ('In Progress', 'In Progress'),
        ('Completed', 'Completed'),
        ('Skipped', 'Skipped'),
    )
    appointment = models.OneToOneField(Appointment, on_delete=models.CASCADE, related_name='queue_token')
    token_number = models.IntegerField()
    date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Waiting')

    class Meta:
        unique_together = ('appointment', 'date')
        ordering = ['-appointment__priority_level', 'token_number']

    def __str__(self):
        return f"Token #{self.token_number} - {self.appointment.patient.user.username} ({self.status})"

class Prescription(models.Model):
    appointment = models.OneToOneField('Appointment', on_delete=models.CASCADE, related_name='prescription')
    
    diagnosis = models.TextField()
    medicines = models.TextField()
    notes = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Prescription for {self.appointment}"