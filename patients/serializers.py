from rest_framework import serializers
from .models import Patient, MedicalRecord, Admission

class PatientSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    assigned_bed = serializers.CharField(source='bed.bed_number', read_only=True)

    class Meta:
        model = Patient
        fields = ['id', 'patient_id', 'username', 'age', 'gender', 'blood_group', 'date_of_birth', 'address', 'medical_history', 'emergency_contact', 'assigned_bed']

class MedicalRecordSerializer(serializers.ModelSerializer):
    doctor_name = serializers.CharField(source='doctor.user.username', read_only=True)

    class Meta:
        model = MedicalRecord
        fields = '__all__'

class AdmissionSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.user.username', read_only=True)
    bed_number = serializers.CharField(source='bed.bed_number', read_only=True)

    class Meta:
        model = Admission
        fields = '__all__'