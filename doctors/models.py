import uuid
from django.db import models
from django.conf import settings

User = settings.AUTH_USER_MODEL

class Doctor(models.Model):
    STATUS_CHOICES = (
        ('Available', 'Available'),
        ('Busy', 'Busy'),
        ('In Surgery', 'In Surgery'),
        ('On Leave', 'On Leave'),
        ('Offline', 'Offline'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='doctor_profile')
    doctor_id = models.CharField(max_length=20, unique=True, blank=True, null=True)
    department = models.ForeignKey('staff.Department', on_delete=models.SET_NULL, null=True, blank=True, related_name='doctors')
    specialization = models.CharField(max_length=100, null=True, blank=True)
    qualifications = models.CharField(max_length=200, null=True, blank=True)
    experience = models.IntegerField(null=True, blank=True, help_text="Years of experience")
    consultation_fee = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    consultation_duration = models.IntegerField(default=15, help_text="Duration of each consultation in minutes")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Available')

    def save(self, *args, **kwargs):
        if not self.doctor_id:
            self.doctor_id = f"DR-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.doctor_id} - {self.user.username}"

class LeaveRequest(models.Model):
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    )
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='leave_requests')
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    reason = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.doctor.user.username} - {self.start_date} to {self.end_date} ({self.status})"

class Availability(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='availabilities')
    day = models.CharField(max_length=10)  # e.g. Monday
    start_time = models.TimeField()
    end_time = models.TimeField()

    def __str__(self):
        return f"{self.doctor.user.username} - {self.day}"