from django.db import models
from django.conf import settings

User = settings.AUTH_USER_MODEL

class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    head_of_department = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='headed_departments')

    def __str__(self):
        return self.name

class StaffProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='staff_profile')
    staff_id = models.CharField(max_length=20, unique=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True, related_name='staff_members')
    designation = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.staff_id} - {self.user.username}"

class Shift(models.Model):
    SHIFT_TYPES = (
        ('Morning', 'Morning'),
        ('Evening', 'Evening'),
        ('Night', 'Night'),
        ('Emergency', 'Emergency'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='shifts')
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='shifts')
    shift_type = models.CharField(max_length=20, choices=SHIFT_TYPES)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.start_time and self.end_time:
            if self.start_time >= self.end_time:
                raise ValidationError("Start time must be before end time.")
            
            # Check for overlaps
            overlapping_shifts = Shift.objects.filter(
                user=self.user,
                start_time__lt=self.end_time,
                end_time__gt=self.start_time
            ).exclude(pk=self.pk)
            
            if overlapping_shifts.exists():
                raise ValidationError(f"This shift overlaps with an existing shift for {self.user.username}.")

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user.username} - {self.shift_type} ({self.start_time.date()})"

class PerformanceMetric(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='performance_metrics')
    month = models.DateField(help_text="The first day of the month for which this metric applies")
    patients_handled = models.IntegerField(default=0)
    attendance_score = models.DecimalField(max_digits=5, decimal_places=2, default=100.0)
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=0.0, help_text="Rating from 1.0 to 5.0")

    def __str__(self):
        return f"{self.user.username} - {self.month.strftime('%B %Y')}"
