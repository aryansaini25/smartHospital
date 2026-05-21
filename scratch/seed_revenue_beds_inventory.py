"""
Seed script to populate revenue, beds, and inventory data.
Run: .\venv\Scripts\python.exe manage.py shell < scratch/seed_revenue_beds_inventory.py
"""
import os, django, sys
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from monitoring.models import Bed, Inventory, Alert, StockTransaction
from billing.models import Bill, Payment
from appointments.models import Appointment
from patients.models import Patient
from doctors.models import Doctor
from django.utils import timezone
from datetime import timedelta
import random

print("=== Seeding Beds ===")
beds_data = [
    # ICU
    {'bed_number': 'ICU-101', 'bed_type': 'icu',          'status': 'occupied',    'room_number': '101', 'ward': 'ICU Wing A',       'floor': 1},
    {'bed_number': 'ICU-102', 'bed_type': 'icu',          'status': 'available',   'room_number': '101', 'ward': 'ICU Wing A',       'floor': 1},
    {'bed_number': 'ICU-103', 'bed_type': 'icu',          'status': 'maintenance', 'room_number': '102', 'ward': 'ICU Wing A',       'floor': 1},
    {'bed_number': 'ICU-201', 'bed_type': 'icu',          'status': 'available',   'room_number': '201', 'ward': 'ICU Wing B',       'floor': 2},
    {'bed_number': 'ICU-202', 'bed_type': 'icu',          'status': 'occupied',    'room_number': '201', 'ward': 'ICU Wing B',       'floor': 2},
    # General
    {'bed_number': 'GEN-201', 'bed_type': 'general',      'status': 'occupied',    'room_number': '201', 'ward': 'General Ward A',   'floor': 2},
    {'bed_number': 'GEN-202', 'bed_type': 'general',      'status': 'available',   'room_number': '201', 'ward': 'General Ward A',   'floor': 2},
    {'bed_number': 'GEN-203', 'bed_type': 'general',      'status': 'maintenance', 'room_number': '202', 'ward': 'General Ward A',   'floor': 2},
    {'bed_number': 'GEN-301', 'bed_type': 'general',      'status': 'available',   'room_number': '301', 'ward': 'General Ward B',   'floor': 3},
    {'bed_number': 'GEN-302', 'bed_type': 'general',      'status': 'reserved',    'room_number': '301', 'ward': 'General Ward B',   'floor': 3},
    {'bed_number': 'GEN-303', 'bed_type': 'general',      'status': 'available',   'room_number': '302', 'ward': 'General Ward B',   'floor': 3},
    {'bed_number': 'GEN-304', 'bed_type': 'general',      'status': 'occupied',    'room_number': '302', 'ward': 'General Ward B',   'floor': 3},
    # Emergency
    {'bed_number': 'EMR-301', 'bed_type': 'emergency',    'status': 'available',   'room_number': 'E-01','ward': 'Emergency Bay',    'floor': 1},
    {'bed_number': 'EMR-302', 'bed_type': 'emergency',    'status': 'occupied',    'room_number': 'E-01','ward': 'Emergency Bay',    'floor': 1},
    {'bed_number': 'EMR-303', 'bed_type': 'emergency',    'status': 'available',   'room_number': 'E-02','ward': 'Emergency Bay',    'floor': 1},
    # Special Care
    {'bed_number': 'SPC-401', 'bed_type': 'special_care', 'status': 'reserved',    'room_number': '401', 'ward': 'Special Care',     'floor': 4},
    {'bed_number': 'SPC-402', 'bed_type': 'special_care', 'status': 'available',   'room_number': '401', 'ward': 'Special Care',     'floor': 4},
    {'bed_number': 'SPC-403', 'bed_type': 'special_care', 'status': 'occupied',    'room_number': '402', 'ward': 'Special Care',     'floor': 4},
]
for b in beds_data:
    obj, created = Bed.objects.update_or_create(
        bed_number=b['bed_number'],
        defaults={**b, 'is_occupied': b['status'] == 'occupied'}
    )
    print(f"  {'Created' if created else 'Updated'}: {b['bed_number']}")

print(f"\nTotal Beds: {Bed.objects.count()}")

print("\n=== Seeding Inventory ===")
inventory_data = [
    # Medicines
    {'item_name': 'Paracetamol 500mg Tablets',      'category': 'Medicine',    'quantity': 1200, 'threshold': 200,  'unit': 'tablets',  'supplier': 'PharmaCo Ltd',      'batch_number': 'B-2024-001'},
    {'item_name': 'Amoxicillin 250mg Capsules',     'category': 'Medicine',    'quantity': 80,   'threshold': 150,  'unit': 'capsules', 'supplier': 'MediSupply Inc',    'batch_number': 'B-2024-002'},
    {'item_name': 'Ibuprofen 400mg Tablets',        'category': 'Medicine',    'quantity': 650,  'threshold': 100,  'unit': 'tablets',  'supplier': 'PharmaCo Ltd',      'batch_number': 'B-2024-003'},
    {'item_name': 'Metformin 500mg Tablets',        'category': 'Medicine',    'quantity': 320,  'threshold': 100,  'unit': 'tablets',  'supplier': 'DiabeCare Pharma',  'batch_number': 'B-2024-004'},
    {'item_name': 'Aspirin 75mg Tablets',           'category': 'Medicine',    'quantity': 900,  'threshold': 200,  'unit': 'tablets',  'supplier': 'PharmaCo Ltd',      'batch_number': 'B-2024-005'},
    {'item_name': 'Atorvastatin 10mg Tablets',      'category': 'Medicine',    'quantity': 45,   'threshold': 100,  'unit': 'tablets',  'supplier': 'CardioMed Ltd',     'batch_number': 'B-2024-006'},
    {'item_name': 'Omeprazole 20mg Capsules',       'category': 'Medicine',    'quantity': 420,  'threshold': 150,  'unit': 'capsules', 'supplier': 'GastroPharm',       'batch_number': 'B-2024-007'},
    # ICU Supplies
    {'item_name': 'ICU Ventilator Tubing Set',      'category': 'ICU Supply',  'quantity': 45,   'threshold': 15,   'unit': 'sets',     'supplier': 'MedEquip Corp',     'batch_number': 'IC-2024-001'},
    {'item_name': 'Central Venous Catheter Kit',    'category': 'ICU Supply',  'quantity': 8,    'threshold': 20,   'unit': 'kits',     'supplier': 'CritCare Supplies', 'batch_number': 'IC-2024-002'},
    {'item_name': 'Infusion Pump Tubing',           'category': 'ICU Supply',  'quantity': 120,  'threshold': 30,   'unit': 'pieces',   'supplier': 'MedEquip Corp',     'batch_number': 'IC-2024-003'},
    # Emergency
    {'item_name': 'Portable Oxygen Cylinder 10L',  'category': 'Emergency',   'quantity': 3,    'threshold': 8,    'unit': 'cylinders','supplier': 'OxygenPlus',        'batch_number': 'EM-2024-001'},
    {'item_name': 'Defibrillator Electrode Pads',  'category': 'Emergency',   'quantity': 24,   'threshold': 10,   'unit': 'pairs',    'supplier': 'CritCare Supplies', 'batch_number': 'EM-2024-002'},
    {'item_name': 'Emergency Crash Cart Supplies',  'category': 'Emergency',   'quantity': 5,    'threshold': 3,    'unit': 'kits',     'supplier': 'EmergencyMed',      'batch_number': 'EM-2024-003'},
    # Equipment
    {'item_name': 'Surgical Gloves (Medium)',       'category': 'Equipment',   'quantity': 2400, 'threshold': 500,  'unit': 'pairs',    'supplier': 'SafeGlove Co',      'batch_number': 'EQ-2024-001'},
    {'item_name': 'Sterile Syringes 5ml',           'category': 'Equipment',   'quantity': 1800, 'threshold': 300,  'unit': 'pieces',   'supplier': 'MediEquip Ltd',     'batch_number': 'EQ-2024-002'},
    {'item_name': 'Blood Pressure Monitor Cuffs',  'category': 'Equipment',   'quantity': 15,   'threshold': 5,    'unit': 'pieces',   'supplier': 'DiagnosticsPro',    'batch_number': 'EQ-2024-003'},
    # Consumables
    {'item_name': 'Sterile Gauze Pads 4x4',        'category': 'Consumable',  'quantity': 3200, 'threshold': 500,  'unit': 'pieces',   'supplier': 'WoundCare Inc',     'batch_number': 'CN-2024-001'},
    {'item_name': 'Surgical Face Masks',            'category': 'Consumable',  'quantity': 2000, 'threshold': 400,  'unit': 'pieces',   'supplier': 'SafeGuard PPE',     'batch_number': 'CN-2024-002'},
    {'item_name': 'Disposable Hospital Gowns',     'category': 'Consumable',  'quantity': 180,  'threshold': 50,   'unit': 'pieces',   'supplier': 'CleanCare Textiles','batch_number': 'CN-2024-003'},
    {'item_name': 'IV Cannula 20G',                'category': 'Consumable',  'quantity': 400,  'threshold': 100,  'unit': 'pieces',   'supplier': 'MediEquip Ltd',     'batch_number': 'CN-2024-004'},
]
for item in inventory_data:
    obj, created = Inventory.objects.update_or_create(
        item_name=item['item_name'],
        defaults=item
    )
    print(f"  {'Created' if created else 'Updated'}: {item['item_name']} (qty: {item['quantity']})")

print(f"\nTotal Inventory Items: {Inventory.objects.count()}")
print("\n=== Seeding Complete ===")
print(f"Beds: {Bed.objects.count()}")
print(f"Inventory: {Inventory.objects.count()}")
print(f"Bills: {Bill.objects.count()}")
print(f"Payments: {Payment.objects.count()}")
