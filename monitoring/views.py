from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import VitalSign, Bed, Inventory, Alert, StockTransaction
from .serializers import VitalSignSerializer, BedSerializer, InventorySerializer, AlertSerializer, StockTransactionSerializer
from accounts.permissions import IsAdmin
import random

class VitalSignListView(generics.ListCreateAPIView):
    queryset = VitalSign.objects.all().order_by('-timestamp')
    serializer_class = VitalSignSerializer
    permission_classes = [permissions.IsAuthenticated]

class BedListCreateView(generics.ListCreateAPIView):
    serializer_class = BedSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = Bed.objects.all().order_by('bed_number')
        bed_type = self.request.query_params.get('bed_type')
        status_filter = self.request.query_params.get('status')
        if bed_type:
            qs = qs.filter(bed_type=bed_type)
        if status_filter:
            qs = qs.filter(status=status_filter)
        return qs

class BedDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Bed.objects.all()
    serializer_class = BedSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

class BedStatsView(APIView):
    """Ward-wise occupancy stats."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        beds = Bed.objects.all()
        total = beds.count()
        available   = beds.filter(status='available').count()
        occupied    = beds.filter(status='occupied').count()
        reserved    = beds.filter(status='reserved').count()
        maintenance = beds.filter(status='maintenance').count()

        ward_stats = {}
        for wtype, label in [('icu','ICU'), ('general','General'), ('emergency','Emergency'), ('special_care','Special Care')]:
            w = beds.filter(bed_type=wtype)
            ward_stats[label] = {
                'total':     w.count(),
                'available': w.filter(status='available').count(),
                'occupied':  w.filter(status='occupied').count(),
            }

        # ICU capacity alert
        icu = ward_stats['ICU']
        if icu['total'] > 0 and icu['occupied'] >= icu['total']:
            Alert.objects.get_or_create(
                title="ICU at Full Capacity",
                is_resolved=False,
                defaults={'message': 'All ICU beds are occupied. No beds available for critical patients.', 'alert_type': 'critical'}
            )

        return Response({
            'total': total, 'available': available,
            'occupied': occupied, 'reserved': reserved, 'maintenance': maintenance,
            'ward_stats': ward_stats,
            'occupancy_pct': round((occupied / total * 100) if total else 0, 1),
        })

class TransferPatientView(APIView):
    """Transfer patient from one bed to another."""
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def post(self, request):
        from patients.models import Patient
        patient_id  = request.data.get('patient_id')
        new_bed_num = request.data.get('new_bed_number')
        try:
            patient  = Patient.objects.get(id=patient_id)
            new_bed  = Bed.objects.get(bed_number=new_bed_num)
            if new_bed.status == 'occupied':
                return Response({'error': 'Target bed is already occupied'}, status=status.HTTP_400_BAD_REQUEST)

            # Clear old bed
            Bed.objects.filter(patient=patient).update(
                is_occupied=False, patient=None, status='available'
            )
            # Assign new bed
            new_bed.is_occupied = True
            new_bed.patient     = patient
            new_bed.status      = 'occupied'
            new_bed.save()
            return Response({'status': f'Patient transferred to bed {new_bed_num}'})
        except (Patient.DoesNotExist, Bed.DoesNotExist) as e:
            return Response({'error': str(e)}, status=status.HTTP_404_NOT_FOUND)

class DischargePatientBedView(APIView):
    """Free a bed on patient discharge."""
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def post(self, request, bed_id):
        try:
            bed = Bed.objects.get(id=bed_id)
            bed.patient     = None
            bed.is_occupied = False
            bed.status      = 'available'
            bed.save()
            return Response({'status': 'Bed freed successfully'})
        except Bed.DoesNotExist:
            return Response({'error': 'Bed not found'}, status=status.HTTP_404_NOT_FOUND)

# ===== INVENTORY VIEWS =====
class InventoryListCreateView(generics.ListCreateAPIView):
    serializer_class = InventorySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = Inventory.objects.all().order_by('item_name')
        category = self.request.query_params.get('category')
        low_stock = self.request.query_params.get('low_stock')
        if category:
            qs = qs.filter(category=category)
        if low_stock == 'true':
            # filter where quantity <= threshold
            from django.db.models import F
            qs = qs.filter(quantity__lte=F('threshold'))
        return qs

class InventoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Inventory.objects.all()
    serializer_class = InventorySerializer
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

class StockUpdateView(APIView):
    """Issue, Restock, or Return stock and auto-generate alerts."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        try:
            item = Inventory.objects.get(pk=pk)
        except Inventory.DoesNotExist:
            return Response({'error': 'Item not found'}, status=status.HTTP_404_NOT_FOUND)

        txn_type = request.data.get('txn_type', 'Issue')
        qty      = int(request.data.get('quantity', 0))
        notes    = request.data.get('notes', '')

        if qty <= 0:
            return Response({'error': 'Quantity must be positive'}, status=status.HTTP_400_BAD_REQUEST)

        # Update stock
        if txn_type in ['Issue', 'Expired']:
            if item.quantity < qty:
                return Response({'error': 'Insufficient stock'}, status=status.HTTP_400_BAD_REQUEST)
            item.quantity -= qty
        else:  # Restock / Return
            item.quantity += qty
        item.save()

        # Record transaction
        StockTransaction.objects.create(item=item, txn_type=txn_type, quantity=qty, notes=notes)

        # Auto-alert if low stock
        if item.quantity <= item.threshold:
            alert_type = 'critical' if item.category in ['Emergency', 'ICU Supply'] else 'warning'
            Alert.objects.get_or_create(
                title=f"Low Stock: {item.item_name}",
                is_resolved=False,
                defaults={
                    'message': f"{item.item_name} ({item.category}) has only {item.quantity} {item.unit} left. Threshold: {item.threshold}.",
                    'alert_type': alert_type,
                }
            )

        return Response(InventorySerializer(item).data)


class InventoryStatsView(APIView):
    """Summary stats for admin dashboard."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        from django.db.models import F, Sum
        items = Inventory.objects.all()
        low   = items.filter(quantity__lte=F('threshold'))
        critical = low.filter(category__in=['Emergency', 'ICU Supply'])
        by_cat = {}
        for c in ['Medicine', 'ICU Supply', 'Emergency', 'Equipment', 'Consumable']:
            by_cat[c] = items.filter(category=c).count()
        return Response({
            'total_items':    items.count(),
            'low_stock':      low.count(),
            'critical':       critical.count(),
            'out_of_stock':   items.filter(quantity=0).count(),
            'by_category':    by_cat,
        })


class AlertListView(generics.ListAPIView):
    queryset = Alert.objects.filter(is_resolved=False).order_by('-created_at')
    serializer_class = AlertSerializer
    permission_classes = [permissions.IsAuthenticated]

class ResolveAlertView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsAdmin]
    def post(self, request, pk):
        try:
            alert = Alert.objects.get(pk=pk)
            alert.is_resolved = True
            alert.save()
            return Response({"status": "Alert resolved"})
        except Alert.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)

class SimulateVitalsView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsAdmin]
    def post(self, request):
        from patients.models import Patient
        patients = Patient.objects.all()
        if not patients.exists():
            return Response({"error": "No patients found"}, status=status.HTTP_400_BAD_REQUEST)
        patient = random.choice(patients)
        vitals = VitalSign.objects.create(
            patient=patient,
            heart_rate=random.randint(60, 140),
            oxygen_level=random.randint(85, 100),
            temperature=random.uniform(36.5, 39.5),
            blood_pressure=f"{random.randint(110, 150)}/{random.randint(70, 95)}"
        )
        if vitals.heart_rate > 120 or vitals.oxygen_level < 90:
            Alert.objects.create(
                title="Vitals Emergency (Sensor)",
                message=f"Patient {patient.user.username} has critical vitals: HR {vitals.heart_rate}, O2 {vitals.oxygen_level}%",
                alert_type="critical"
            )
        return Response(VitalSignSerializer(vitals).data)

class PatientBedView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def get(self, request):
        try:
            patient = request.user.patient_profile
            bed = Bed.objects.filter(patient=patient).first()
            if bed:
                return Response(BedSerializer(bed).data)
            return Response({"status": "Not admitted"}, status=status.HTTP_404_NOT_FOUND)
        except Exception:
            return Response(status=status.HTTP_400_BAD_REQUEST)

class AssignBedView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsAdmin]
    def post(self, request):
        patient_id = request.data.get("patient_id")
        bed_number = request.data.get("bed_number")
        from patients.models import Patient
        try:
            patient = Patient.objects.get(id=patient_id)
            bed = Bed.objects.get(bed_number=bed_number)
            Bed.objects.filter(patient=patient).update(is_occupied=False, patient=None)
            bed.is_occupied = True
            bed.patient = patient
            bed.save()
            return Response({"status": f"Bed {bed_number} assigned to {patient.user.username}"})
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

