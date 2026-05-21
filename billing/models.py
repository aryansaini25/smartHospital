from django.db import models
from appointments.models import Appointment
from django.utils import timezone
import uuid
from datetime import timedelta

class Bill(models.Model):
    appointment = models.OneToOneField(Appointment, on_delete=models.CASCADE, related_name='bill')
    
    invoice_number = models.CharField(max_length=50, unique=True, blank=True)
    
    consultation_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    medicine_charges = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    other_charges = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text="Discount amount")
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Tax percentage (e.g., 18.00 for 18%)")
    
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, blank=True)
    status = models.CharField(max_length=20, choices=[
        ('Pending', 'Pending'),
        ('Partial', 'Partial'),
        ('Paid', 'Paid')
    ], default='Pending')
    
    created_at = models.DateTimeField(auto_now_add=True)
    due_date = models.DateField(blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.invoice_number:
            self.invoice_number = f"INV-{timezone.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
        if not self.due_date:
            self.due_date = timezone.now().date() + timedelta(days=7)
            
        subtotal = self.consultation_fee + self.medicine_charges + self.other_charges - self.discount
        if subtotal < 0:
            subtotal = 0
            
        tax_amount = subtotal * (self.tax_rate / 100)
        self.total_amount = subtotal + tax_amount
        
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.invoice_number} - {self.status}"

class Payment(models.Model):
    bill = models.ForeignKey(Bill, on_delete=models.CASCADE, related_name='payments')
    amount_paid = models.DecimalField(max_digits=12, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=[
        ('Cash', 'Cash'),
        ('Card', 'Card'),
        ('UPI', 'UPI'),
        ('Online', 'Online')
    ])
    transaction_id = models.CharField(max_length=100, blank=True, null=True)
    status = models.CharField(max_length=20, choices=[
        ('Success', 'Success'),
        ('Failed', 'Failed'),
        ('Pending', 'Pending')
    ], default='Success')
    payment_date = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Update Bill status based on total payments
        if self.status == 'Success':
            total_paid = sum(p.amount_paid for p in self.bill.payments.filter(status='Success'))
            if total_paid >= self.bill.total_amount:
                self.bill.status = 'Paid'
            elif total_paid > 0:
                self.bill.status = 'Partial'
            else:
                self.bill.status = 'Pending'
            self.bill.save()

    def __str__(self):
        return f"Payment of {self.amount_paid} for {self.bill.invoice_number}"