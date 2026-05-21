from rest_framework import serializers
from .models import Bill, Payment
from appointments.serializers import AppointmentSerializer

class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = '__all__'
        read_only_fields = ['payment_date']

class BillSerializer(serializers.ModelSerializer):
    payments = PaymentSerializer(many=True, read_only=True)
    appointment_details = AppointmentSerializer(source='appointment', read_only=True)

    class Meta:
        model = Bill
        fields = '__all__'
        read_only_fields = ['appointment', 'total_amount', 'consultation_fee', 'invoice_number', 'status']