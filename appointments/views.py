from rest_framework import generics, permissions
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import PermissionDenied
from .models import Appointment, Prescription, QueueToken
from .serializers import AppointmentSerializer, PrescriptionSerializer, QueueTokenSerializer
from accounts.permissions import IsPatient, IsDoctor, IsAdmin


from monitoring.utils import process_symptoms, auto_assign_bed
from monitoring.models import Alert

# Patient books appointment
class BookAppointmentView(generics.CreateAPIView):
    serializer_class = AppointmentSerializer
    permission_classes = [permissions.IsAuthenticated, IsPatient]

    def perform_create(self, serializer):
        patient = self.request.user.patient_profile
        appointment = serializer.save(patient=patient)
        
        # Create Queue Token for the appointment date
        last_token = QueueToken.objects.filter(
            appointment__doctor=appointment.doctor,
            date=appointment.date
        ).order_by('-token_number').first()
        
        next_token_number = (last_token.token_number + 1) if last_token else 1
        QueueToken.objects.create(
            appointment=appointment,
            token_number=next_token_number,
            date=appointment.date,
            status='Waiting'
        )

        # 🧠 AI Emergency Detection
        if appointment.notes:
            level = process_symptoms(appointment.notes)
            
            if level != "NORMAL":
                # Create Real-Time Alert
                Alert.objects.create(
                    title=f"Symptom Emergency (AI Analysis)",
                    message=f"Patient {patient.user.username}: {appointment.notes}",
                    alert_type=level.lower() # 'critical' or 'warning'
                )
                
                # 🛌 Auto-Bed Assignment for Critical Cases
                if level == "CRITICAL":
                    bed = auto_assign_bed(patient)
                    if bed:
                        print(f"Auto-assigned Bed {bed.bed_number} to {patient.user.username}")


# Patient views own appointments
class PatientAppointmentList(generics.ListAPIView):
    serializer_class = AppointmentSerializer
    permission_classes = [permissions.IsAuthenticated, IsPatient]

    def get_queryset(self):
        return Appointment.objects.filter(
            patient=self.request.user.patient_profile
        ).order_by('-date', '-time')


# Doctor views appointments
class DoctorAppointmentList(generics.ListAPIView):
    serializer_class = AppointmentSerializer
    permission_classes = [permissions.IsAuthenticated, IsDoctor]

    def get_queryset(self):
        return Appointment.objects.filter(
            doctor=self.request.user.doctor_profile
        ).order_by('-date', '-time')


class CreatePrescriptionView(generics.CreateAPIView):
    serializer_class = PrescriptionSerializer
    permission_classes = [permissions.IsAuthenticated, IsDoctor]

    def perform_create(self, serializer):
        appointment = get_object_or_404(
            Appointment, id=self.kwargs['appointment_id']
        )

        # Ensure doctor owns appointment
        if appointment.doctor != self.request.user.doctor_profile:
            raise PermissionDenied("You cannot prescribe for this appointment")

        serializer.save(appointment=appointment)

        # Update appointment status
        appointment.status = 'completed'
        appointment.save()

        # Update queue token status if exists
        if hasattr(appointment, 'queue_token'):
            appointment.queue_token.status = 'Completed'
            appointment.queue_token.save()

class PatientPrescriptionView(generics.RetrieveAPIView):
    serializer_class = PrescriptionSerializer
    permission_classes = [permissions.IsAuthenticated, IsPatient]

    def get_object(self):
        appointment = get_object_or_404(
            Appointment, id=self.kwargs['appointment_id']
        )

        if appointment.patient != self.request.user.patient_profile:
            raise PermissionDenied("Not allowed")

        return get_object_or_404(Prescription, appointment=appointment)

class QueueTokenListView(generics.ListAPIView):
    serializer_class = QueueTokenSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Allow doctors to see their queue, and patients to see the queue for their doctor on that day
        # For simplicity, returning all tokens matching doctor and date if provided via query params
        doctor_id = self.request.query_params.get('doctor_id')
        date = self.request.query_params.get('date')
        qs = QueueToken.objects.all()
        if doctor_id:
            qs = qs.filter(appointment__doctor__id=doctor_id)
        if date:
            qs = qs.filter(date=date)
        return qs

class QueueStatusUpdateView(generics.UpdateAPIView):
    queryset = QueueToken.objects.all()
    serializer_class = QueueTokenSerializer
    permission_classes = [permissions.IsAuthenticated] # Should be IsDoctor or Receptionist