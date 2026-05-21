from rest_framework import serializers
from .models import Doctor, Availability, LeaveRequest

class AvailabilitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Availability
        fields = ['id', 'day', 'start_time', 'end_time']

class LeaveRequestSerializer(serializers.ModelSerializer):
    doctor_name = serializers.CharField(source='doctor.user.username', read_only=True)

    class Meta:
        model = LeaveRequest
        fields = '__all__'

class DoctorSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    user_id = serializers.IntegerField(source='user.id', read_only=True)
    availabilities = AvailabilitySerializer(many=True, read_only=True)
    department_name = serializers.CharField(source='department.name', read_only=True)

    class Meta:
        model = Doctor
        fields = ['id', 'doctor_id', 'username', 'user_id', 'department_name', 'specialization', 'qualifications', 'experience', 'consultation_fee', 'status', 'availabilities']