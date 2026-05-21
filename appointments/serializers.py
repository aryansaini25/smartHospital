from rest_framework import serializers
from .models import Appointment, QueueToken, Prescription

class QueueTokenSerializer(serializers.ModelSerializer):
    class Meta:
        model = QueueToken
        fields = '__all__'
        read_only_fields = ['appointment', 'token_number', 'date']

class AppointmentSerializer(serializers.ModelSerializer):
    queue_token = QueueTokenSerializer(read_only=True)
    doctor_name = serializers.CharField(source='doctor.user.username', read_only=True)

    class Meta:
        model = Appointment
        fields = '__all__'
        read_only_fields = ['patient', 'status', 'appointment_id', 'priority_level', 'reminder_sent']

    def validate(self, data):
        doctor = data.get('doctor')
        date = data.get('date')
        time = data.get('time')
        if doctor and date and time:
            # ❌ Prevent double booking
            conflicts = Appointment.objects.filter(doctor=doctor, date=date, time=time).exclude(status__in=['cancelled', 'completed'])
            if self.instance:
                conflicts = conflicts.exclude(pk=self.instance.pk)
            if conflicts.exists():
                raise serializers.ValidationError("This slot is already booked.")
        return data

class PrescriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Prescription
        fields = '__all__'
        read_only_fields = ['appointment']