from django.db import models
from patients.models import Patient
from doctors.models import Doctor

class VitalSign(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='vitals')
    heart_rate = models.IntegerField(help_text="BPM")
    oxygen_level = models.IntegerField(help_text="Percentage")
    temperature = models.DecimalField(max_digits=5, decimal_places=2, help_text="Celsius")
    blood_pressure = models.CharField(max_length=20, help_text="e.g. 120/80")
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Vitals for {self.patient.user.username} at {self.timestamp}"

class Bed(models.Model):
    BED_TYPES = (
        ('icu', 'ICU'),
        ('general', 'General'),
        ('emergency', 'Emergency'),
        ('special_care', 'Special Care'),
    )
    STATUS_CHOICES = (
        ('available',    'Available'),
        ('occupied',     'Occupied'),
        ('reserved',     'Reserved'),
        ('maintenance',  'Maintenance'),
    )
    bed_number  = models.CharField(max_length=20, unique=True)
    bed_type    = models.CharField(max_length=20, choices=BED_TYPES)
    status      = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')
    room_number = models.CharField(max_length=20, null=True, blank=True)
    ward        = models.CharField(max_length=50, null=True, blank=True)
    floor       = models.IntegerField(null=True, blank=True)
    is_occupied = models.BooleanField(default=False)
    patient     = models.OneToOneField(Patient, on_delete=models.SET_NULL, null=True, blank=True, related_name='bed')
    notes       = models.TextField(blank=True)
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Bed {self.bed_number} ({self.bed_type}) — {self.status}"

class Inventory(models.Model):
    CATEGORY_CHOICES = [
        ('Medicine', 'Medicine'),
        ('ICU Supply', 'ICU Supply'),
        ('Emergency', 'Emergency'),
        ('Equipment', 'Equipment'),
        ('Consumable', 'Consumable'),
    ]
    item_name    = models.CharField(max_length=100)
    category     = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default='Medicine')
    quantity     = models.IntegerField()
    threshold    = models.IntegerField(default=10, help_text="Alert if quantity falls below this")
    unit         = models.CharField(max_length=20, default='units')
    expiry_date  = models.DateField(null=True, blank=True)
    batch_number = models.CharField(max_length=50, null=True, blank=True)
    supplier     = models.CharField(max_length=100, null=True, blank=True)
    manufacturer = models.CharField(max_length=100, null=True, blank=True)
    last_updated = models.DateTimeField(auto_now=True)

    def is_low_stock(self):
        return self.quantity <= self.threshold

    def __str__(self):
        return self.item_name

class StockTransaction(models.Model):
    TRANSACTION_TYPES = [('Restock', 'Restock'), ('Issue', 'Issue'), ('Return', 'Return'), ('Expired', 'Expired')]
    item        = models.ForeignKey(Inventory, on_delete=models.CASCADE, related_name='transactions')
    txn_type    = models.CharField(max_length=20, choices=TRANSACTION_TYPES)
    quantity    = models.IntegerField()
    notes       = models.TextField(blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.txn_type} {self.quantity} of {self.item.item_name}"

class Alert(models.Model):
    ALERT_TYPES = (
        ('critical', 'Critical'),
        ('warning', 'Warning'),
        ('info', 'Info'),
    )
    title = models.CharField(max_length=100)
    message = models.TextField()
    alert_type = models.CharField(max_length=20, choices=ALERT_TYPES)
    is_resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"[{self.alert_type.upper()}] {self.title}"
