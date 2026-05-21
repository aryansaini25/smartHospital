"""
==============================================================
  SmartHospital — Australia Demo Seeder
  Run: python manage.py shell < scratch/seed_australia.py
  OR:  python scratch/seed_australia.py  (from project root)
==============================================================
  Seeds:
    - 1 Admin superuser
    - 8 Departments
    - 10 Doctors  (with availability slots & shifts)
    - 20 Patients (with medical history)
    - 40 Appointments (various statuses)
    - 30 Prescriptions
    - 35 Bills + Payments
    - 30 Beds (ICU / General / Emergency / Special Care)
    - 25 Inventory items
    - 20 Vital-sign readings
    - 5  Emergency Alerts
==============================================================
"""

import os
import sys
import django
import random
from decimal import Decimal
from datetime import date, timedelta, datetime, time

# ── Bootstrap Django if run as a plain script ──────────────────
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

# ── Imports (must come AFTER django.setup) ─────────────────────
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.db import transaction

from staff.models       import Department, Shift, PerformanceMetric
from doctors.models     import Doctor, Availability
from patients.models    import Patient, MedicalRecord, Admission
from appointments.models import Appointment, QueueToken, Prescription
from billing.models     import Bill, Payment
from monitoring.models  import Bed, Inventory, VitalSign, Alert

User = get_user_model()

# ══════════════════════════════════════════════════════════════
#  HELPER
# ══════════════════════════════════════════════════════════════

def rdate(days_back_max=180, days_back_min=1):
    """Return a random past date."""
    return date.today() - timedelta(days=random.randint(days_back_min, days_back_max))

def rdatetime(days_back_max=60, days_back_min=1):
    """Return a random past datetime (timezone-aware)."""
    base = timezone.now() - timedelta(
        days=random.randint(days_back_min, days_back_max),
        hours=random.randint(0, 23),
        minutes=random.randint(0, 59),
    )
    return base

def future_date(days_min=1, days_max=30):
    return date.today() + timedelta(days=random.randint(days_min, days_max))

def make_user(username, email, password, role, first_name, last_name, phone):
    user, created = User.objects.get_or_create(
        username=username,
        defaults=dict(
            email=email, role=role,
            first_name=first_name, last_name=last_name,
            phone=phone, is_active=True,
        )
    )
    if created:
        user.set_password(password)
        user.save()
    return user, created

print("\n" + "═"*60)
print("  SmartHospital — Australia Demo Seeder  🏥🦘")
print("═"*60)

# ══════════════════════════════════════════════════════════════
#  1. ADMIN
# ══════════════════════════════════════════════════════════════
print("\n[1/9] Creating admin user...")
admin_user, _ = User.objects.get_or_create(
    username='admin',
    defaults=dict(
        email='admin@royalsydneyhospital.com.au',
        role='admin', is_superuser=True, is_staff=True,
        first_name='James', last_name='Crawford',
        phone='+61 2 9382 7111',
    )
)
admin_user.set_password('admin123')
admin_user.save()
print(f"  ✓ admin / admin123  →  {admin_user.email}")

# ══════════════════════════════════════════════════════════════
#  2. DEPARTMENTS
# ══════════════════════════════════════════════════════════════
print("\n[2/9] Creating departments...")
DEPT_DATA = [
    ("Cardiology",         "Diagnosis and treatment of heart conditions including coronary artery disease and arrhythmias."),
    ("Neurology",          "Specialises in disorders of the nervous system, brain, and spinal cord."),
    ("Orthopaedics",       "Surgical and non-surgical treatment of musculoskeletal system disorders."),
    ("Emergency Medicine", "24/7 immediate care for acute illnesses and trauma cases across all age groups."),
    ("Paediatrics",        "Medical care for infants, children, and adolescents up to 18 years of age."),
    ("Oncology",           "Cancer diagnosis, chemotherapy, radiation, and palliative care services."),
    ("Obstetrics & Gynaecology", "Women's reproductive health, prenatal care, labour, and postnatal services."),
    ("General Surgery",    "Broad range of elective and emergency surgical procedures and post-op care."),
]
depts = {}
for name, desc in DEPT_DATA:
    d, created = Department.objects.get_or_create(name=name, defaults={'description': desc})
    depts[name] = d
    print(f"  {'✓ Created' if created else '– Exists '}: {name}")

# ══════════════════════════════════════════════════════════════
#  3. DOCTORS
# ══════════════════════════════════════════════════════════════
print("\n[3/9] Creating doctors...")
DOCTOR_DATA = [
    # (username, email, first, last, phone, dept_key, spec, qual, exp, fee, duration, status)
    ("dr.olivia.chen",   "o.chen@royalsydney.com.au",    "Olivia",   "Chen",      "+61 2 9382 2001",
     "Cardiology",           "Interventional Cardiology",  "MBBS, FRACP",  15, 350, 30, "Available"),
    ("dr.liam.murphy",   "l.murphy@royalsydney.com.au",  "Liam",     "Murphy",    "+61 2 9382 2002",
     "Neurology",            "Stroke & Epilepsy",          "MBBS, FRACP",  12, 320, 30, "Available"),
    ("dr.sophie.nguyen", "s.nguyen@royalsydney.com.au",  "Sophie",   "Nguyen",    "+61 2 9382 2003",
     "Orthopaedics",         "Sports Medicine & Joints",   "MBBS, FRACS",  10, 290, 30, "Available"),
    ("dr.noah.patel",    "n.patel@royalsydney.com.au",   "Noah",     "Patel",     "+61 2 9382 2004",
     "Emergency Medicine",   "Trauma & Critical Care",     "MBBS, FACEM",   8, 270, 20, "Available"),
    ("dr.emma.wilson",   "e.wilson@royalsydney.com.au",  "Emma",     "Wilson",    "+61 2 9382 2005",
     "Paediatrics",          "Neonatal Intensive Care",    "MBBS, FRACP",  11, 300, 30, "Available"),
    ("dr.jack.thompson", "j.thompson@royalsydney.com.au","Jack",     "Thompson",  "+61 2 9382 2006",
     "Oncology",             "Breast & Lung Oncology",     "MBBS, FRACP",  14, 380, 45, "Available"),
    ("dr.mia.garcia",    "m.garcia@royalsydney.com.au",  "Mia",      "Garcia",    "+61 2 9382 2007",
     "Obstetrics & Gynaecology","High-Risk Pregnancy",    "MBBS, FRANZCOG",9, 310, 30, "Available"),
    ("dr.ethan.brooks",  "e.brooks@royalsydney.com.au",  "Ethan",    "Brooks",    "+61 2 9382 2008",
     "General Surgery",      "Laparoscopic & Bariatric",   "MBBS, FRACS",  18, 400, 45, "Available"),
    ("dr.ava.kelly",     "a.kelly@royalsydney.com.au",   "Ava",      "Kelly",     "+61 2 9382 2009",
     "Cardiology",           "Electrophysiology",          "MBBS, FRACP",   7, 330, 30, "Available"),
    ("dr.oliver.smith",  "o.smith@royalsydney.com.au",   "Oliver",   "Smith",     "+61 2 9382 2010",
     "Neurology",            "Neurodegeneration",          "MBBS, FRACP",   9, 305, 30, "Available"),
]

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
doctors = []
for (uname, email, fn, ln, phone, dept_key, spec, qual, exp, fee, dur, status) in DOCTOR_DATA:
    user, created = make_user(uname, email, 'doctor123', 'doctor', fn, ln, phone)
    doctor, dc = Doctor.objects.get_or_create(
        user=user,
        defaults=dict(
            department=depts[dept_key],
            specialization=spec, qualifications=qual,
            experience=exp, consultation_fee=Decimal(str(fee)),
            consultation_duration=dur, status=status,
        )
    )
    # Availability slots
    if dc or not doctor.availabilities.exists():
        Availability.objects.filter(doctor=doctor).delete()
        for day in random.sample(DAYS, k=random.randint(3, 5)):
            Availability.objects.create(
                doctor=doctor, day=day,
                start_time=time(9, 0), end_time=time(17, 0)
            )
    doctors.append(doctor)
    print(f"  {'✓' if created else '–'} Dr. {fn} {ln}  ({dept_key})")

# ══════════════════════════════════════════════════════════════
#  4. PATIENTS
# ══════════════════════════════════════════════════════════════
print("\n[4/9] Creating patients...")
PATIENT_DATA = [
    # (username, first, last, age, gender, blood, dob, address, history, emergency_ph)
    ("james.hartley",   "James",   "Hartley",  45, "Male",   "A+",  date(1979,3,12),
     "42 Bondi Rd, Bondi Beach NSW 2026",
     "Type 2 Diabetes, Hypertension", "+61 412 345 001"),
    ("sofia.rodriguez", "Sofia",   "Rodriguez",32, "Female", "B-",  date(1992,7,8),
     "15 Collins St, Melbourne VIC 3000",
     "Asthma, Seasonal Allergies", "+61 412 345 002"),
    ("ethan.nguyen",    "Ethan",   "Nguyen",   67, "Male",   "O+",  date(1957,11,23),
     "8 Queen St, Brisbane QLD 4000",
     "Coronary Artery Disease, Dyslipidaemia", "+61 412 345 003"),
    ("isabella.kim",    "Isabella","Kim",       28, "Female", "AB+", date(1996,5,14),
     "22 Grenfell St, Adelaide SA 5000",
     "Anxiety Disorder, PCOS", "+61 412 345 004"),
    ("oliver.brown",    "Oliver",  "Brown",    55, "Male",   "A-",  date(1969,9,2),
     "5 Murray St, Perth WA 6000",
     "Osteoarthritis, Gout", "+61 412 345 005"),
    ("ava.smith",       "Ava",     "Smith",    41, "Female", "O-",  date(1983,1,29),
     "30 Elizabeth St, Hobart TAS 7000",
     "Hypothyroidism, Migraine", "+61 412 345 006"),
    ("noah.taylor",     "Noah",    "Taylor",   73, "Male",   "B+",  date(1951,6,18),
     "19 Mitchell St, Darwin NT 0800",
     "COPD, Atrial Fibrillation", "+61 412 345 007"),
    ("mia.anderson",    "Mia",     "Anderson", 36, "Female", "A+",  date(1988,12,5),
     "101 London Circuit, Canberra ACT 2600",
     "Irritable Bowel Syndrome, Anaemia", "+61 412 345 008"),
    ("liam.wilson",     "Liam",    "Wilson",   22, "Male",   "O+",  date(2002,4,11),
     "77 Pacific Hwy, Chatswood NSW 2067",
     "Eczema, Sports-related Knee Injury", "+61 412 345 009"),
    ("charlotte.moore", "Charlotte","Moore",   59, "Female", "AB-", date(1965,8,30),
     "44 Flinders St, Melbourne VIC 3000",
     "Breast Cancer (Remission), Osteoporosis", "+61 412 345 010"),
    ("william.jones",   "William", "Jones",    48, "Male",   "A+",  date(1976,2,14),
     "3 Eagle St, Brisbane QLD 4000",
     "Type 1 Diabetes, Neuropathy", "+61 412 345 011"),
    ("amelia.white",    "Amelia",  "White",    33, "Female", "B+",  date(1991,10,7),
     "12 Rundle Mall, Adelaide SA 5000",
     "Endometriosis, Anaemia", "+61 412 345 012"),
    ("henry.martin",    "Henry",   "Martin",   61, "Male",   "O-",  date(1963,7,19),
     "88 St Georges Terrace, Perth WA 6000",
     "Prostate Hypertrophy, Hypertension", "+61 412 345 013"),
    ("ella.thompson",   "Ella",    "Thompson", 27, "Female", "A-",  date(1997,3,25),
     "5 Salamanca Pl, Hobart TAS 7004",
     "Major Depressive Disorder", "+61 412 345 014"),
    ("jack.harris",     "Jack",    "Harris",   80, "Male",   "B-",  date(1944,9,4),
     "22 Smith St, Darwin NT 0800",
     "Alzheimer's Disease, Hypertension, Heart Failure", "+61 412 345 015"),
    ("scarlett.jackson","Scarlett","Jackson",  44, "Female", "O+",  date(1980,12,31),
     "15 City Walk, Canberra ACT 2601",
     "Lupus, Fibromyalgia", "+61 412 345 016"),
    ("charlie.lee",     "Charlie", "Lee",      52, "Male",   "A+",  date(1972,5,3),
     "60 Macquarie St, Sydney NSW 2000",
     "Kidney Stones, Hypertension", "+61 412 345 017"),
    ("grace.walker",    "Grace",   "Walker",   39, "Female", "AB+", date(1985,11,17),
     "18 Bourke St, Melbourne VIC 3000",
     "Rheumatoid Arthritis, Raynaud's Syndrome", "+61 412 345 018"),
    ("lucas.hall",      "Lucas",   "Hall",     70, "Male",   "O+",  date(1954,1,8),
     "9 Adelaide St, Brisbane QLD 4000",
     "Parkinson's Disease, Depression", "+61 412 345 019"),
    ("chloe.young",     "Chloe",   "Young",    25, "Female", "B+",  date(1999,6,22),
     "34 Hindley St, Adelaide SA 5000",
     "Polycystic Ovary Syndrome, Thyroid Nodule", "+61 412 345 020"),
]

patients = []
for (uname, fn, ln, age, gender, blood, dob, addr, history, emph) in PATIENT_DATA:
    user, created = make_user(
        uname, f"{uname}@gmail.com.au",
        'patient123', 'patient', fn, ln, emph
    )
    patient, pc = Patient.objects.get_or_create(
        user=user,
        defaults=dict(
            age=age, gender=gender, blood_group=blood,
            date_of_birth=dob, address=addr,
            medical_history=history, emergency_contact=emph,
        )
    )
    patients.append(patient)
    print(f"  {'✓' if created else '–'} {fn} {ln}  ({addr[:30]}...)")

# ══════════════════════════════════════════════════════════════
#  5. APPOINTMENTS + PRESCRIPTIONS
# ══════════════════════════════════════════════════════════════
print("\n[5/9] Creating appointments & prescriptions...")

DIAGNOSES = [
    ("Hypertensive Crisis",    "Amlodipine 10mg daily, Ramipril 5mg daily",                 "Restrict salt, daily BP monitoring"),
    ("Type 2 Diabetes",        "Metformin 500mg twice daily, Jardiance 10mg daily",          "HbA1c recheck in 3 months"),
    ("Acute Myocardial Infarction","Aspirin 100mg, Atorvastatin 40mg, Bisoprolol 5mg",       "Cardiac rehab referral, no strenuous activity"),
    ("Migraine",               "Sumatriptan 50mg PRN, Topiramate 25mg nightly",              "Avoid triggers, hydration, sleep hygiene"),
    ("Asthma Exacerbation",    "Salbutamol inhaler 200mcg PRN, Budesonide 200mcg BD",        "Spirometry in 6 weeks, avoid smoke"),
    ("Osteoarthritis Knee",    "Naproxen 500mg BD with food, Paracetamol 1g QID",            "Physio referral, weight reduction plan"),
    ("Community-Acquired Pneumonia","Amoxicillin 500mg TDS x 7 days, Azithromycin 500mg daily x5","Chest X-ray follow-up in 4 weeks"),
    ("Depressive Episode",     "Escitalopram 10mg daily, Melatonin 2mg nocte",               "Psychology referral, lifestyle modification"),
    ("Urinary Tract Infection","Trimethoprim 300mg nocte x 7 days",                         "Increase fluid intake, repeat MSU in 2 weeks"),
    ("Hyperlipidaemia",        "Rosuvastatin 20mg daily",                                    "Lipid panel in 3 months, Mediterranean diet"),
    ("Atrial Fibrillation",    "Apixaban 5mg BD, Bisoprolol 2.5mg daily",                   "Echo referral, avoid caffeine and alcohol"),
    ("GERD",                   "Omeprazole 20mg before breakfast, Gaviscon PRN",             "Avoid spicy food, elevate bed head"),
    ("Anxiety Disorder",       "Sertraline 50mg daily, Lorazepam 0.5mg PRN",                "CBT referral, mindfulness exercises"),
    ("Iron Deficiency Anaemia","Ferrous sulfate 325mg BD, Vitamin C 500mg with each dose",  "Repeat FBE in 6 weeks, dietary iron sources"),
    ("Acute Appendicitis",     "Ceftriaxone 1g IV pre-op, Metronidazole 500mg IV",          "Laparoscopic appendicectomy scheduled"),
]
NOTES_LIST = [
    "Patient responded well. Review in 2 weeks.",
    "Referred to specialist. Follow-up bloodwork ordered.",
    "Symptoms improving. Continue current management.",
    "Patient education provided on lifestyle modifications.",
    "Imaging results reviewed. Watchful waiting approach.",
    "No adverse reactions to medication noted.",
    "Physiotherapy commenced. Progress satisfactory.",
]

APT_STATUSES = ['confirmed', 'completed', 'completed', 'completed', 'pending', 'cancelled']

appointments = []
appt_count = 0
for i in range(40):
    patient = random.choice(patients)
    doctor  = random.choice(doctors)
    status  = random.choice(APT_STATUSES)
    appt_date = rdate(120, 1) if status in ['completed','confirmed','cancelled'] else future_date(1, 14)
    appt_time = time(random.randint(9, 16), random.choice([0, 15, 30, 45]))
    apt_type  = random.choice(['Regular', 'Follow-up', 'Emergency'])

    # skip if this exact slot already exists
    if Appointment.objects.filter(doctor=doctor, date=appt_date, time=appt_time).exclude(status__in=['cancelled','completed']).exists():
        continue

    try:
        with transaction.atomic():
            appt = Appointment.objects.create(
                patient=patient, doctor=doctor,
                date=appt_date, time=appt_time,
                status=status, appointment_type=apt_type,
                notes=random.choice(NOTES_LIST),
            )
            appointments.append(appt)
            appt_count += 1

            # Queue token for non-cancelled
            if status != 'cancelled':
                day_count = Appointment.objects.filter(doctor=doctor, date=appt_date).exclude(status='cancelled').count()
                QueueToken.objects.get_or_create(
                    appointment=appt,
                    defaults=dict(
                        token_number=day_count,
                        date=appt_date,
                        status='Completed' if status == 'completed' else 'Waiting',
                    )
                )

            # Prescription for completed appointments
            if status == 'completed' and not hasattr(appt, 'prescription'):
                diag, meds, notes = random.choice(DIAGNOSES)
                Prescription.objects.get_or_create(
                    appointment=appt,
                    defaults=dict(diagnosis=diag, medicines=meds, notes=notes)
                )
    except Exception as e:
        pass  # skip conflicts silently

print(f"  ✓ {appt_count} appointments created")

# ══════════════════════════════════════════════════════════════
#  6. BILLS & PAYMENTS
# ══════════════════════════════════════════════════════════════
print("\n[6/9] Creating bills & payments...")
completed_appts = Appointment.objects.filter(status='completed').exclude(bill__isnull=False)
bill_count  = 0
pay_count   = 0
METHODS = ['Cash', 'Card', 'Card', 'Online', 'UPI']

for appt in completed_appts:
    try:
        with transaction.atomic():
            fee  = float(appt.doctor.consultation_fee or 250)
            meds = round(random.uniform(20, 180), 2)
            other= round(random.uniform(0,  120), 2)
            disc = round(random.uniform(0, fee * 0.1), 2)

            bill = Bill.objects.create(
                appointment=appt,
                consultation_fee=Decimal(str(fee)),
                medicine_charges=Decimal(str(meds)),
                other_charges=Decimal(str(other)),
                discount=Decimal(str(disc)),
                tax_rate=Decimal('10.00'),   # Australia GST 10%
                status='Pending',
            )
            bill_count += 1

            # Payment decision: 70% fully paid, 15% partial, 15% pending
            roll = random.random()
            if roll < 0.70:
                Payment.objects.create(
                    bill=bill,
                    amount_paid=bill.total_amount,
                    payment_method=random.choice(METHODS),
                    status='Success',
                )
                pay_count += 1
            elif roll < 0.85:
                Payment.objects.create(
                    bill=bill,
                    amount_paid=round(bill.total_amount * Decimal('0.5'), 2),
                    payment_method=random.choice(METHODS),
                    status='Success',
                )
                pay_count += 1
    except Exception:
        pass

print(f"  ✓ {bill_count} bills, {pay_count} payments created")

# ══════════════════════════════════════════════════════════════
#  7. BEDS
# ══════════════════════════════════════════════════════════════
print("\n[7/9] Creating beds...")
BED_SPEC = [
    # (bed_number, bed_type, ward, room, floor, status)
    ("ICU-01","icu","Critical Care Unit","R-101",1,"occupied"),
    ("ICU-02","icu","Critical Care Unit","R-101",1,"occupied"),
    ("ICU-03","icu","Critical Care Unit","R-102",1,"available"),
    ("ICU-04","icu","Critical Care Unit","R-102",1,"available"),
    ("ICU-05","icu","Critical Care Unit","R-103",1,"maintenance"),
    ("EMG-01","emergency","Emergency Ward","R-201",2,"occupied"),
    ("EMG-02","emergency","Emergency Ward","R-201",2,"occupied"),
    ("EMG-03","emergency","Emergency Ward","R-202",2,"available"),
    ("EMG-04","emergency","Emergency Ward","R-202",2,"reserved"),
    ("GEN-01","general","North Wing","R-301",3,"occupied"),
    ("GEN-02","general","North Wing","R-301",3,"occupied"),
    ("GEN-03","general","North Wing","R-302",3,"available"),
    ("GEN-04","general","North Wing","R-302",3,"available"),
    ("GEN-05","general","North Wing","R-303",3,"available"),
    ("GEN-06","general","South Wing","R-304",3,"occupied"),
    ("GEN-07","general","South Wing","R-304",3,"available"),
    ("GEN-08","general","South Wing","R-305",3,"reserved"),
    ("GEN-09","general","East Wing","R-306",4,"available"),
    ("GEN-10","general","East Wing","R-306",4,"occupied"),
    ("GEN-11","general","East Wing","R-307",4,"maintenance"),
    ("SC-01","special_care","Cardiac Monitoring","R-401",4,"occupied"),
    ("SC-02","special_care","Cardiac Monitoring","R-401",4,"occupied"),
    ("SC-03","special_care","Neuro Monitoring","R-402",4,"available"),
    ("SC-04","special_care","Neuro Monitoring","R-402",4,"reserved"),
    ("SC-05","special_care","Post-Op Recovery","R-403",5,"occupied"),
    ("SC-06","special_care","Post-Op Recovery","R-403",5,"available"),
    ("GEN-12","general","West Wing","R-501",5,"available"),
    ("GEN-13","general","West Wing","R-501",5,"occupied"),
    ("GEN-14","general","West Wing","R-502",5,"available"),
    ("GEN-15","general","Maternity","R-503",5,"occupied"),
]

occupied_patients = list(patients)
random.shuffle(occupied_patients)
occ_idx = 0
bed_count = 0
for (bnum, btype, ward, room, floor, bstatus) in BED_SPEC:
    bed, created = Bed.objects.get_or_create(
        bed_number=bnum,
        defaults=dict(
            bed_type=btype, ward=ward,
            room_number=room, floor=floor,
            status=bstatus,
            is_occupied=(bstatus == 'occupied'),
        )
    )
    if created and bstatus == 'occupied' and occ_idx < len(occupied_patients):
        bed.patient = occupied_patients[occ_idx]
        bed.save()
        occ_idx += 1
    if created:
        bed_count += 1
print(f"  ✓ {bed_count} beds created ({occ_idx} assigned to patients)")

# ══════════════════════════════════════════════════════════════
#  8. INVENTORY
# ══════════════════════════════════════════════════════════════
print("\n[8/9] Creating inventory items...")
INVENTORY_DATA = [
    # (name, category, qty, threshold, unit, supplier, expiry_offset_days, batch)
    ("Paracetamol 500mg",          "Medicine",   850, 100, "tablets",  "Aspen Pharmacare AU",   365, "BTCH-2024-PA"),
    ("Amoxicillin 500mg",          "Medicine",   420,  80, "capsules", "Pfizer Australia",      300, "BTCH-2024-AM"),
    ("Metformin 500mg",            "Medicine",   630,  90, "tablets",  "Apotex Pty Ltd",        400, "BTCH-2024-MF"),
    ("Atorvastatin 40mg",          "Medicine",   310,  60, "tablets",  "Mylan Australia",       500, "BTCH-2024-AT"),
    ("Salbutamol 100mcg Inhaler",  "Medicine",    45,  20, "inhalers", "GSK Australia",         365, "BTCH-2024-SB"),
    ("Omeprazole 20mg",            "Medicine",   270,  50, "capsules", "AstraZeneca AU",        420, "BTCH-2024-OM"),
    ("Amlodipine 10mg",            "Medicine",   190,  40, "tablets",  "Novartis Australia",    380, "BTCH-2024-AML"),
    ("Morphine Sulfate 10mg/mL",   "Medicine",    55,  20, "vials",    "Mayne Pharma Group",    180, "BTCH-2024-MS"),
    ("IV Normal Saline 0.9% 1L",   "ICU Supply", 320,  80, "bags",     "Baxter Australia",      730, "BTCH-2024-NS"),
    ("IV Dextrose 5% 500mL",       "ICU Supply", 210,  60, "bags",     "Fresenius Kabi AU",     730, "BTCH-2024-DX"),
    ("Adrenaline 1mg/mL",          "Emergency",   28,  15, "ampoules", "Pfizer Australia",      365, "BTCH-2024-AD"),
    ("Atropine 600mcg/mL",         "Emergency",   35,  15, "ampoules", "AstraZeneca AU",        365, "BTCH-2024-ARP"),
    ("Defibrillator Pads (Adult)", "Emergency",   18,  10, "pairs",    "Zoll Medical AU",       730, "BTCH-2024-DEF"),
    ("Surgical Gloves (Medium)",   "Consumable", 950, 200, "pairs",    "Ansell Healthcare AU",  365, "BTCH-2024-GLV"),
    ("Surgical Masks (Type IIR)",  "Consumable",1200, 300, "units",    "3M Australia",          365, "BTCH-2024-MSK"),
    ("Syringes 10mL",              "Consumable", 780, 150, "units",    "BD Australia",          730, "BTCH-2024-SYR"),
    ("Gauze Dressings 10x10cm",    "Consumable", 540, 100, "units",    "Smith+Nephew AU",       730, "BTCH-2024-GDR"),
    ("ECG Electrodes (Pack 50)",   "Equipment",   32,  10, "packs",    "Philips Healthcare AU", 730, "BTCH-2024-ECG"),
    ("Pulse Oximeter Probes",      "Equipment",   14,   5, "units",    "Masimo Corporation AU", 730, "BTCH-2024-POX"),
    ("Foley Catheter 14Fr",        "ICU Supply",  90,  25, "units",    "Coloplast AU",          365, "BTCH-2024-CTH"),
    ("Nasogastric Tubes 14Fr",     "ICU Supply",  45,  15, "units",    "Covidien AU",           365, "BTCH-2024-NGT"),
    ("Blood Collection Tubes",     "Consumable", 680, 120, "tubes",    "BD Australia",          365, "BTCH-2024-BCT"),
    ("Insulin Glargine 100u/mL",   "Medicine",    72,  20, "vials",    "Sanofi Australia",      180, "BTCH-2024-INS"),
    ("Midazolam 5mg/mL",           "Medicine",    18,   8, "vials",    "Pfizer Australia",      365, "BTCH-2024-MID"),
    ("Suture Kit 3-0 Vicryl",      "Consumable", 120,  30, "kits",     "Ethicon AU",            730, "BTCH-2024-SUT"),
]

inv_count = 0
for (name, cat, qty, thresh, unit, supplier, exp_days, batch) in INVENTORY_DATA:
    expiry = date.today() + timedelta(days=exp_days)
    item, created = Inventory.objects.get_or_create(
        item_name=name,
        defaults=dict(
            category=cat, quantity=qty, threshold=thresh,
            unit=unit, supplier=supplier,
            expiry_date=expiry, batch_number=batch,
        )
    )
    if created:
        inv_count += 1
print(f"  ✓ {inv_count} inventory items created")

# ══════════════════════════════════════════════════════════════
#  9. VITAL SIGNS, ALERTS & SHIFTS
# ══════════════════════════════════════════════════════════════
print("\n[9/9] Creating vitals, alerts & staff shifts...")

# Vitals for admitted patients
vital_count = 0
admitted_patients = [p for p in patients if hasattr(p, 'bed') and p.bed is not None]
if not admitted_patients:
    admitted_patients = patients[:10]  # fallback

for patient in admitted_patients[:12]:
    for _ in range(random.randint(2, 4)):
        hr  = random.randint(58, 115)
        o2  = random.randint(88, 100)
        temp = round(random.uniform(36.2, 38.8), 1)
        sbp = random.randint(105, 165)
        dbp = random.randint(65, 100)
        VitalSign.objects.create(
            patient=patient,
            heart_rate=hr,
            oxygen_level=o2,
            temperature=temp,
            blood_pressure=f"{sbp}/{dbp}",
        )
        vital_count += 1

print(f"  ✓ {vital_count} vital sign records")

# Emergency Alerts
ALERT_DATA = [
    ("ICU-01 Critical: Low O2 Saturation (Sensor)",
     "Patient in ICU-01 has SpO2 of 88%. Immediate intervention required.",
     "critical"),
    ("Low Stock: Adrenaline 1mg/mL",
     "Adrenaline 1mg/mL (Emergency) has only 28 ampoules left. Threshold: 15.",
     "warning"),
    ("Code Blue — Bay 3, Emergency Ward",
     "Cardiac arrest reported in Bay 3, Emergency Ward. Crash team dispatched.",
     "critical"),
    ("ICU Bed Capacity Alert",
     "ICU is at 80% capacity. 2 beds remaining. Elective admissions to be deferred.",
     "warning"),
    ("Medication Expiry Alert: Morphine Sulfate",
     "Morphine Sulfate 10mg/mL batch BTCH-2024-MS expires in 180 days. Audit required.",
     "info"),
]
for title, msg, atype in ALERT_DATA:
    Alert.objects.get_or_create(
        title=title,
        defaults=dict(message=msg, alert_type=atype, is_resolved=False)
    )
print(f"  ✓ {len(ALERT_DATA)} alerts seeded")

# Staff Shifts — current week
SHIFT_TIMES = {
    'Morning': (time(7, 0),  time(15, 0)),
    'Evening': (time(15, 0), time(23, 0)),
    'Night':   (time(23, 0), time(7, 0)),
}
shift_count = 0
today = date.today()
week_start = today - timedelta(days=today.weekday())  # Monday
for doctor in doctors:
    dept = doctor.department
    if not dept:
        continue
    for day_offset in range(7):
        shift_date = week_start + timedelta(days=day_offset)
        stype = 'Morning' if day_offset < 5 else 'Evening'
        start_h, end_h = SHIFT_TIMES[stype]
        start_dt = timezone.make_aware(datetime.combine(shift_date, start_h))
        if stype == 'Night':
            end_dt = timezone.make_aware(datetime.combine(shift_date + timedelta(days=1), end_h))
        else:
            end_dt = timezone.make_aware(datetime.combine(shift_date, end_h))

        if not Shift.objects.filter(user=doctor.user, start_time__date=shift_date).exists():
            try:
                Shift.objects.create(
                    user=doctor.user, department=dept,
                    shift_type=stype, start_time=start_dt, end_time=end_dt,
                )
                shift_count += 1
            except Exception:
                pass

print(f"  ✓ {shift_count} staff shifts created")

# ══════════════════════════════════════════════════════════════
#  SUMMARY
# ══════════════════════════════════════════════════════════════
print("\n" + "═"*60)
print("  🎉  Seeding complete! Summary:")
print("═"*60)
print(f"  Admin users   : {User.objects.filter(is_superuser=True).count()}")
print(f"  Departments   : {Department.objects.count()}")
print(f"  Doctors       : {Doctor.objects.count()}")
print(f"  Patients      : {Patient.objects.count()}")
print(f"  Appointments  : {Appointment.objects.count()}")
print(f"  Prescriptions : {Prescription.objects.count()}")
print(f"  Bills         : {Bill.objects.count()}")
print(f"  Payments      : {Payment.objects.count()}")
print(f"  Beds          : {Bed.objects.count()}")
print(f"  Inventory     : {Inventory.objects.count()}")
print(f"  Vitals        : {VitalSign.objects.count()}")
print(f"  Alerts        : {Alert.objects.count()}")
print(f"  Shifts        : {Shift.objects.count()}")
print("═"*60)
print("\n  Login credentials:")
print("  ┌─────────────┬──────────────────────┬────────────┬──────────┐")
print("  │ Role        │ Username             │ Password   │ Portal   │")
print("  ├─────────────┼──────────────────────┼────────────┼──────────┤")
print("  │ Admin       │ admin                │ admin123   │ /admin/  │")
print("  │ Doctor      │ dr.olivia.chen       │ doctor123  │ /        │")
print("  │ Doctor      │ dr.liam.murphy       │ doctor123  │ /        │")
print("  │ Patient     │ james.hartley        │ patient123 │ /        │")
print("  │ Patient     │ sofia.rodriguez      │ patient123 │ /        │")
print("  └─────────────┴──────────────────────┴────────────┴──────────┘")
print("\n  Hospital: Royal Sydney Hospital 🏥  |  Location: Sydney, NSW, Australia 🇦🇺\n")
