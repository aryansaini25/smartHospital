from rest_framework import serializers
from .models import User
from django.contrib.auth.hashers import make_password
from patients.models import Patient
from doctors.models import Doctor

class RegisterSerializer(serializers.ModelSerializer):
    gender = serializers.CharField(write_only=True, required=False, allow_null=True)

    class Meta:
        model = User
        fields = ['username', 'password', 'email', 'role', 'phone', 'gender']

    def create(self, validated_data):
        gender = validated_data.pop('gender', None)
        validated_data['password'] = make_password(validated_data['password'])
        user = super().create(validated_data)
        
        # The patient profile is created via signals; update it with gender if present
        if gender and hasattr(user, 'patient_profile'):
            patient = user.patient_profile
            patient.gender = gender
            patient.save()
            
        return user