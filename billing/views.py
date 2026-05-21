from rest_framework import generics, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404, render
from rest_framework.exceptions import PermissionDenied, ValidationError
from django.db.models import Sum, Count, Q
from .models import Bill, Payment
from .serializers import BillSerializer, PaymentSerializer
from appointments.models import Appointment
from accounts.permissions import IsDoctor, IsPatient

class CreateBillView(generics.CreateAPIView):
    serializer_class = BillSerializer
    permission_classes = [permissions.IsAuthenticated, IsDoctor]

    def perform_create(self, serializer):
        appointment = get_object_or_404(
            Appointment, id=self.kwargs['appointment_id']
        )

        if appointment.doctor != self.request.user.doctor_profile:
            raise PermissionDenied("Not your appointment")

        if hasattr(appointment, 'bill'):
            raise ValidationError({"detail": "Bill already exists for this appointment"})

        serializer.save(
            appointment=appointment,
            consultation_fee=appointment.doctor.consultation_fee
        )


class PatientBillView(generics.RetrieveAPIView):
    serializer_class = BillSerializer
    permission_classes = [permissions.IsAuthenticated, IsPatient]

    def get_object(self):
        appointment = get_object_or_404(
            Appointment, id=self.kwargs['appointment_id']
        )

        if appointment.patient != self.request.user.patient_profile:
            raise PermissionDenied("Not allowed")

        return get_object_or_404(Bill, appointment=appointment)


class RecordPaymentView(generics.CreateAPIView):
    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        bill = get_object_or_404(Bill, id=self.kwargs['bill_id'])
        serializer.save(bill=bill)


class RevenueSummaryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        from django.db.models.functions import TruncMonth
        from django.db.models import Sum, Count
        from datetime import datetime
        import calendar

        bills = Bill.objects.all()
        payments = Payment.objects.filter(status='Success')

        total_billed    = bills.aggregate(t=Sum('total_amount'))['t'] or 0
        total_collected = payments.aggregate(t=Sum('amount_paid'))['t'] or 0
        pending_count   = bills.filter(status='Pending').count()
        paid_count      = bills.filter(status='Paid').count()
        partial_count   = bills.filter(status='Partial').count()

        # Payment method breakdown
        method_totals = {}
        for method in ['Cash', 'Card', 'UPI', 'Online']:
            method_totals[method] = float(
                payments.filter(payment_method=method).aggregate(t=Sum('amount_paid'))['t'] or 0
            )

        # Monthly revenue for chart (last 6 months)
        monthly = []
        now = datetime.now()
        for i in range(5, -1, -1):
            yr  = now.year if now.month - i > 0 else now.year - 1
            mo  = (now.month - i - 1) % 12 + 1
            amt = float(
                payments.filter(payment_date__year=yr, payment_date__month=mo)
                .aggregate(t=Sum('amount_paid'))['t'] or 0
            )
            monthly.append({'month': calendar.month_abbr[mo], 'year': yr, 'amount': amt})

        # All bills for table
        all_bills = bills.select_related('appointment__patient__user', 'appointment__doctor__user').order_by('-created_at')
        bills_list = []
        for b in all_bills:
            try:
                patient_name = b.appointment.patient.user.username
                doctor_name  = b.appointment.doctor.user.username
            except Exception:
                patient_name = '—'
                doctor_name  = '—'
            bills_list.append({
                'id':             b.id,
                'invoice_number': b.invoice_number,
                'patient':        patient_name,
                'doctor':         doctor_name,
                'total_amount':   float(b.total_amount),
                'status':         b.status,
                'created_at':     b.created_at.strftime('%Y-%m-%d'),
                'due_date':       str(b.due_date) if b.due_date else None,
            })

        # Recent 10 payments
        recent      = payments.order_by('-payment_date')[:10]
        recent_data = PaymentSerializer(recent, many=True).data

        return Response({
            'total_billed':    float(total_billed),
            'total_collected': float(total_collected),
            'outstanding':     float(total_billed - total_collected),
            'bills_pending':   pending_count,
            'bills_paid':      paid_count,
            'bills_partial':   partial_count,
            'by_method':       method_totals,
            'monthly_revenue': monthly,
            'recent_payments': recent_data,
            'all_bills':       bills_list,
        })


def invoice_print_view(request, bill_id):
    bill = get_object_or_404(Bill, id=bill_id)
    return render(request, 'billing/invoice_print.html', {'bill': bill})