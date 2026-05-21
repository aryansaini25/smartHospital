import datetime
import random
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

# Model Imports
from accounts.models import User
from staff.models import Department, StaffProfile, Shift, PerformanceMetric
from doctors.models import Doctor, LeaveRequest, Availability
from patients.models import Patient, MedicalRecord, Admission
from appointments.models import Appointment, QueueToken, Prescription
from billing.models import Bill, Payment
from monitoring.models import VitalSign, Bed, Inventory, StockTransaction, Alert

class Command(BaseCommand):
    help = 'Seeds the database with smart hospital mock data.'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.WARNING("Starting database seeding process..."))

        try:
            with transaction.atomic():
                self.clear_existing_data()
                
                # 1. Create Departments
                self.stdout.write("Seeding Departments...")
                departments = self.create_departments()
                
                # 2. Create Users
                self.stdout.write("Seeding Users...")
                users = self.create_users()
                
                # Update Department heads
                self.assign_department_heads(departments, users)
                
                # 3. Create Doctors & Availabilities
                self.stdout.write("Seeding Doctors...")
                doctors = self.create_doctors(users, departments)
                
                # 4. Create Patients
                self.stdout.write("Seeding Patients...")
                patients = self.create_patients(users)
                
                # 5. Create Staff Profiles, Shifts, & Metrics
                self.stdout.write("Seeding Staff Data...")
                self.create_staff_data(users, departments)
                
                # 6. Create Beds & Bed Assignments
                self.stdout.write("Seeding Beds & Bed Admissions...")
                beds = self.create_beds(patients)
                
                # 7. Create Appointments, Tokens, & Prescriptions
                self.stdout.write("Seeding Appointments...")
                appointments = self.create_appointments(patients, doctors)
                
                # 8. Create Bills & Payments
                self.stdout.write("Seeding Billing & Payments...")
                self.create_billing_and_payments(appointments)
                
                # 9. Create Vitals & Alerts (including critical data for Aryan)
                self.stdout.write("Seeding Vitals & Alerts...")
                self.create_vitals_and_alerts(patients)
                
                # 10. Create Inventory & Transactions
                self.stdout.write("Seeding Inventory & Stock Transactions...")
                self.create_inventory()

            self.stdout.write(self.style.SUCCESS("Database seeded successfully!"))

        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error seeding database: {e}"))
            raise e

    def clear_existing_data(self):
        self.stdout.write("Clearing existing database records in dependency order...")
        
        # Delete billing, prescriptions, queue tokens, appointments
        Payment.objects.all().delete()
        Bill.objects.all().delete()
        Prescription.objects.all().delete()
        QueueToken.objects.all().delete()
        Appointment.objects.all().delete()
        
        # Delete patient stays, records, vitals, alerts, beds
        Admission.objects.all().delete()
        MedicalRecord.objects.all().delete()
        VitalSign.objects.all().delete()
        Alert.objects.all().delete()
        
        # Dissociate bed patient relationships to avoid on_delete conflicts
        Bed.objects.all().update(patient=None)
        Bed.objects.all().delete()
        
        # Delete inventory
        StockTransaction.objects.all().delete()
        Inventory.objects.all().delete()
        
        # Delete doctor details
        LeaveRequest.objects.all().delete()
        Availability.objects.all().delete()
        Doctor.objects.all().delete()
        
        # Delete staff details
        Shift.objects.all().delete()
        PerformanceMetric.objects.all().delete()
        StaffProfile.objects.all().delete()
        
        # Clear department relationship to Head of Dept before deleting
        Department.objects.all().update(head_of_department=None)
        Department.objects.all().delete()
        
        # Delete Users except superusers if we want, but let's clear all User records
        # to ensure the admin credentials match perfectly with user instructions!
        User.objects.all().delete()

    def create_departments(self):
        dept_data = [
            ("Cardiology", "Specializes in heart and vascular system diagnostics and treatments."),
            ("Neurology", "Specializes in neurological disorders, brain, and spinal column treatments."),
            ("Pediatrics", "Specializes in medical care for infants, children, and adolescents."),
            ("Orthopedics", "Specializes in musculoskeletal system surgery and rehabilitation."),
            ("General Medicine", "Primary healthcare, diagnosis, and non-surgical treatments."),
            ("Intensive Care Unit (ICU)", "Dedicated care unit for patients suffering from life-threatening conditions."),
        ]
        
        depts = {}
        for name, desc in dept_data:
            dept = Department.objects.create(name=name, description=desc)
            depts[name] = dept
        return depts

    def create_users(self):
        # We need specific usernames and roles:
        # admin: adminpassword (role: admin)
        # Aryan: admin (role: patient)
        # himanshu: Admin (role: doctor)
        
        users = {}
        
        # 1. Superuser / Admin
        admin_user = User.objects.create_superuser(
            username="admin",
            email="admin@smarthospital.com",
            password="adminpassword",
            role="admin",
            phone="9876543210"
        )
        users["admin"] = admin_user
        
        # 2. Doctor Himanshu
        doc_himanshu = User.objects.create_user(
            username="himanshu",
            email="himanshu@smarthospital.com",
            password="Admin",
            role="doctor",
            phone="9123456780"
        )
        users["himanshu"] = doc_himanshu
        
        # 3. Doctor Smith
        doc_smith = User.objects.create_user(
            username="dr_smith",
            email="dr_smith@smarthospital.com",
            password="Admin",
            role="doctor",
            phone="9123456781"
        )
        users["dr_smith"] = doc_smith

        # 4. Doctor Jones
        doc_jones = User.objects.create_user(
            username="dr_jones",
            email="dr_jones@smarthospital.com",
            password="Admin",
            role="doctor",
            phone="9123456782"
        )
        users["dr_jones"] = doc_jones

        # 5. Patient Aryan
        pat_aryan = User.objects.create_user(
            username="Aryan",
            email="aryan@example.com",
            password="admin",
            role="patient",
            phone="9000000001"
        )
        users["Aryan"] = pat_aryan

        # 6. Patient John Doe
        pat_john = User.objects.create_user(
            username="john_doe",
            email="john@example.com",
            password="admin",
            role="patient",
            phone="9000000002"
        )
        users["john_doe"] = pat_john

        # 7. Patient Jane Smith
        pat_jane = User.objects.create_user(
            username="jane_smith",
            email="jane@example.com",
            password="admin",
            role="patient",
            phone="9000000003"
        )
        users["jane_smith"] = pat_jane

        # 8. Nurse Joy
        nurse_joy = User.objects.create_user(
            username="nurse_joy",
            email="joy@smarthospital.com",
            password="admin",
            role="nurse",
            phone="9500000001"
        )
        users["nurse_joy"] = nurse_joy

        # 9. Nurse Kelly
        nurse_kelly = User.objects.create_user(
            username="nurse_kelly",
            email="kelly@smarthospital.com",
            password="admin",
            role="nurse",
            phone="9500000002"
        )
        users["nurse_kelly"] = nurse_kelly

        return users

    def assign_department_heads(self, departments, users):
        departments["Cardiology"].head_of_department = users["himanshu"]
        departments["Cardiology"].save()
        departments["Neurology"].head_of_department = users["dr_smith"]
        departments["Neurology"].save()
        departments["Pediatrics"].head_of_department = users["dr_jones"]
        departments["Pediatrics"].save()

    def create_doctors(self, users, departments):
        doctors = {}
        
        # 1. Himanshu (Cardiology)
        doc1 = Doctor.objects.get(user=users["himanshu"])
        doc1.department = departments["Cardiology"]
        doc1.specialization = "Interventional Cardiology"
        doc1.qualifications = "MD, DM (Cardiology), FACC"
        doc1.experience = 14
        doc1.consultation_fee = Decimal("1500.00")
        doc1.consultation_duration = 20
        doc1.status = "Available"
        doc1.save()
        doctors["himanshu"] = doc1

        # 2. Dr. Smith (Neurology)
        doc2 = Doctor.objects.get(user=users["dr_smith"])
        doc2.department = departments["Neurology"]
        doc2.specialization = "Stroke & Epilepsy Care"
        doc2.qualifications = "MD, DM (Neurology)"
        doc2.experience = 8
        doc2.consultation_fee = Decimal("1200.00")
        doc2.consultation_duration = 15
        doc2.status = "Available"
        doc2.save()
        doctors["dr_smith"] = doc2

        # 3. Dr. Jones (Pediatrics)
        doc3 = Doctor.objects.get(user=users["dr_jones"])
        doc3.department = departments["Pediatrics"]
        doc3.specialization = "Pediatric Pulmonology"
        doc3.qualifications = "MD (Pediatrics), Fellowship in Pulmonology"
        doc3.experience = 10
        doc3.consultation_fee = Decimal("1000.00")
        doc3.consultation_duration = 15
        doc3.status = "Busy"
        doc3.save()
        doctors["dr_jones"] = doc3

        # Create doctor availabilities
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
        for doc in [doc1, doc2, doc3]:
            for day in days:
                Availability.objects.create(
                    doctor=doc,
                    day=day,
                    start_time=datetime.time(9, 0),
                    end_time=datetime.time(17, 0)
                )

            # Seed a past leave request for one doctor
            LeaveRequest.objects.create(
                doctor=doc,
                start_date=timezone.now().date() + datetime.timedelta(days=15),
                end_date=timezone.now().date() + datetime.timedelta(days=17),
                status="Pending",
                reason="Attending International Medical Conference"
            )

        return doctors

    def create_patients(self, users):
        patients = {}
        
        # 1. Aryan
        p1 = Patient.objects.get(user=users["Aryan"])
        p1.age = 25
        p1.gender = "Male"
        p1.blood_group = "O+"
        p1.date_of_birth = datetime.date(2001, 5, 12)
        p1.address = "102 Emerald Heights, Block B, Sector 62, Noida"
        p1.medical_history = "Mild Asthma. History of seasonal allergic rhinitis."
        p1.emergency_contact = "9888877777"
        p1.save()
        patients["Aryan"] = p1

        # 2. John Doe
        p2 = Patient.objects.get(user=users["john_doe"])
        p2.age = 45
        p2.gender = "Male"
        p2.blood_group = "A+"
        p2.date_of_birth = datetime.date(1981, 11, 4)
        p2.address = "74-A Green Meadows, Sector 15, Gurgaon"
        p2.medical_history = "Type 2 Diabetes controlled with metformin. No known drug allergies."
        p2.emergency_contact = "9111122222"
        p2.save()
        patients["john_doe"] = p2

        # 3. Jane Smith
        p3 = Patient.objects.get(user=users["jane_smith"])
        p3.age = 30
        p3.gender = "Female"
        p3.blood_group = "B-"
        p3.date_of_birth = datetime.date(1996, 7, 23)
        p3.address = "Apartment 405, Riverview Suites, New Delhi"
        p3.medical_history = "Mild hypertension. Family history of coronary artery disease."
        p3.emergency_contact = "9222233333"
        p3.save()
        patients["jane_smith"] = p3

        return patients

    def create_staff_data(self, users, departments):
        # Create profiles for Nurses
        nurse_joy_profile = StaffProfile.objects.create(
            user=users["nurse_joy"],
            staff_id="ST-JOY99",
            department=departments["Intensive Care Unit (ICU)"],
            designation="Senior Intensive Care Nurse"
        )
        
        nurse_kelly_profile = StaffProfile.objects.create(
            user=users["nurse_kelly"],
            staff_id="ST-KELLY88",
            department=departments["Cardiology"],
            designation="Cardiology Clinic Nurse"
        )

        # Create Shifts
        today = timezone.now().replace(hour=8, minute=0, second=0, microsecond=0)
        Shift.objects.create(
            user=users["nurse_joy"],
            department=departments["Intensive Care Unit (ICU)"],
            shift_type="Morning",
            start_time=today,
            end_time=today + datetime.timedelta(hours=8)
        )

        tomorrow = today + datetime.timedelta(days=1)
        Shift.objects.create(
            user=users["nurse_kelly"],
            department=departments["Cardiology"],
            shift_type="Night",
            start_time=tomorrow.replace(hour=20),
            end_time=tomorrow.replace(hour=20) + datetime.timedelta(hours=8)
        )

        # Performance metrics
        first_day_of_month = timezone.now().date().replace(day=1)
        PerformanceMetric.objects.create(
            user=users["nurse_joy"],
            month=first_day_of_month,
            patients_handled=42,
            attendance_score=98.5,
            rating=Decimal("4.8")
        )
        PerformanceMetric.objects.create(
            user=users["nurse_kelly"],
            month=first_day_of_month,
            patients_handled=35,
            attendance_score=95.0,
            rating=Decimal("4.5")
        )

    def create_beds(self, patients):
        beds = []
        
        # ICU Beds
        icu1 = Bed.objects.create(
            bed_number="ICU-101",
            bed_type="icu",
            status="occupied",
            room_number="101-A",
            ward="ICU Ward",
            floor=1,
            is_occupied=True,
            patient=patients["Aryan"],
            notes="Assigned to Aryan. Requires continuous ECG, pulse oximetry, and temperature monitoring."
        )
        beds.append(icu1)

        icu2 = Bed.objects.create(
            bed_number="ICU-102",
            bed_type="icu",
            status="available",
            room_number="101-B",
            ward="ICU Ward",
            floor=1,
            is_occupied=False,
            notes="Cleaned and prepared for new admissions."
        )
        beds.append(icu2)

        # General Beds
        gen1 = Bed.objects.create(
            bed_number="GEN-201",
            bed_type="general",
            status="occupied",
            room_number="201-1",
            ward="General Ward A",
            floor=2,
            is_occupied=True,
            patient=patients["john_doe"],
            notes="Routine postoperative bed rest stay."
        )
        beds.append(gen1)

        gen2 = Bed.objects.create(
            bed_number="GEN-202",
            bed_type="general",
            status="available",
            room_number="201-2",
            ward="General Ward A",
            floor=2,
            is_occupied=False
        )
        beds.append(gen2)

        gen3 = Bed.objects.create(
            bed_number="GEN-203",
            bed_type="general",
            status="maintenance",
            room_number="202-1",
            ward="General Ward B",
            floor=2,
            is_occupied=False,
            notes="Bed guard rail repair in progress."
        )
        beds.append(gen3)

        # Emergency Bed
        emr1 = Bed.objects.create(
            bed_number="EMR-301",
            bed_type="emergency",
            status="available",
            room_number="Triage 1",
            ward="Emergency Ward",
            floor=1,
            is_occupied=False
        )
        beds.append(emr1)

        # Special Care Bed
        spc1 = Bed.objects.create(
            bed_number="SPC-401",
            bed_type="special_care",
            status="reserved",
            room_number="401-Private",
            ward="VIP Suite Ward",
            floor=4,
            is_occupied=False,
            notes="Reserved for executive checkup schedule tomorrow."
        )
        beds.append(spc1)

        # Create Admissions
        Admission.objects.create(
            patient=patients["Aryan"],
            bed=icu1,
            admission_date=timezone.now() - datetime.timedelta(days=2),
            status="Admitted",
            discharge_summary=""
        )

        Admission.objects.create(
            patient=patients["john_doe"],
            bed=gen1,
            admission_date=timezone.now() - datetime.timedelta(days=1),
            status="Admitted",
            discharge_summary=""
        )

        # Add one discharged admission for John Doe's history
        past_stay = Admission.objects.create(
            patient=patients["john_doe"],
            bed=None,
            admission_date=timezone.now() - datetime.timedelta(days=30),
            discharge_date=timezone.now() - datetime.timedelta(days=28),
            status="Discharged",
            discharge_summary="Patient was admitted for blood sugar stabilisation. Successfully regulated with IV fluids and insulin dosage titration. Discharged in stable condition with daily Metformin prescription."
        )

        return beds

    def create_appointments(self, patients, doctors):
        appointments = []
        
        # Appointment dates and times
        today_date = timezone.now().date()
        yesterday_date = today_date - datetime.timedelta(days=1)
        tomorrow_date = today_date + datetime.timedelta(days=1)

        # 1. Past completed appointment: John Doe with Himanshu (Yesterday, 10:00 AM)
        apt1 = Appointment.objects.create(
            patient=patients["john_doe"],
            doctor=doctors["himanshu"],
            date=yesterday_date,
            time=datetime.time(10, 0),
            status="completed",
            appointment_type="Regular",
            priority_level=0,
            notes="Patient complained of minor chest tightness when walking fast. Advised ECG."
        )
        appointments.append(apt1)

        # Create Prescription for completed appointment
        Prescription.objects.create(
            appointment=apt1,
            diagnosis="Angina suspect, mild coronary insufficiency.",
            medicines="1. Tab. Aspirin 75mg — Once daily after lunch\n2. Tab. Atorvastatin 20mg — Once daily at night before sleep\n3. Tab. Metoprolol 25mg — Twice daily (morning & night)",
            notes="Avoid high-fat diet. Schedule treadmill test next week. Come immediately to emergency if chest pain radiates to left arm."
        )

        # 2. Present Active appointment: Aryan with Himanshu (Today, 11:00 AM)
        apt2 = Appointment.objects.create(
            patient=patients["Aryan"],
            doctor=doctors["himanshu"],
            date=today_date,
            time=datetime.time(11, 0),
            status="confirmed",
            appointment_type="Emergency",
            priority_level=2,
            notes="Admitted with acute respiratory distress and tachycardia."
        )
        appointments.append(apt2)

        # Create Queue token for today's appointment
        QueueToken.objects.create(
            appointment=apt2,
            token_number=1,
            date=today_date,
            status="In Progress"
        )

        # 3. Future scheduled appointment: Jane Smith with Dr. Smith (Tomorrow, 2:00 PM)
        apt3 = Appointment.objects.create(
            patient=patients["jane_smith"],
            doctor=doctors["dr_smith"],
            date=tomorrow_date,
            time=datetime.time(14, 0),
            status="confirmed",
            appointment_type="Follow-up",
            priority_level=1,
            notes="Follow-up consultation for migraine and sleep pattern review."
        )
        appointments.append(apt3)

        # Queue token for tomorrow
        QueueToken.objects.create(
            appointment=apt3,
            token_number=1,
            date=tomorrow_date,
            status="Waiting"
        )

        # 4. Pending appointment: Aryan with Dr. Jones (Tomorrow, 10:30 AM)
        apt4 = Appointment.objects.create(
            patient=patients["Aryan"],
            doctor=doctors["dr_jones"],
            date=tomorrow_date,
            time=datetime.time(10, 30),
            status="pending",
            appointment_type="Regular",
            priority_level=0,
            notes="General asthma follow-up."
        )
        appointments.append(apt4)

        return appointments

    def create_billing_and_payments(self, appointments):
        # Bill for completed appointment 1 (John Doe)
        bill1 = Bill.objects.create(
            appointment=appointments[0], # John Doe's completed visit
            consultation_fee=Decimal("1500.00"),
            medicine_charges=Decimal("850.50"),
            other_charges=Decimal("200.00"),
            discount=Decimal("150.00"),
            tax_rate=Decimal("18.00"),
            status="Paid"
        )

        # Payment for Bill 1
        Payment.objects.create(
            bill=bill1,
            amount_paid=bill1.total_amount,
            payment_method="UPI",
            transaction_id="TXN-UPI-YST1029348",
            status="Success"
        )

        # Bill for current emergency appointment 2 (Aryan)
        bill2 = Bill.objects.create(
            appointment=appointments[1], # Aryan's ICU visit
            consultation_fee=Decimal("1500.00"),
            medicine_charges=Decimal("4500.00"),
            other_charges=Decimal("15000.00"), # ICU charges
            discount=Decimal("0.00"),
            tax_rate=Decimal("18.00"),
            status="Pending"
        )

    def create_vitals_and_alerts(self, patients):
        # 1. Normal vitals historical logs for John Doe
        time_now = timezone.now()
        for hours_ago in [12, 8, 4, 1]:
            VitalSign.objects.create(
                patient=patients["john_doe"],
                heart_rate=random.randint(72, 85),
                oxygen_level=random.randint(97, 99),
                temperature=Decimal(f"{random.uniform(36.4, 37.0):.2f}"),
                blood_pressure="125/82",
                timestamp=time_now - datetime.timedelta(hours=hours_ago)
            )

        # 2. Vitals logs for Aryan (Admitted patient)
        # Seed two historical relatively normal records
        VitalSign.objects.create(
            patient=patients["Aryan"],
            heart_rate=92,
            oxygen_level=96,
            temperature=Decimal("37.2"),
            blood_pressure="130/85",
            timestamp=time_now - datetime.timedelta(hours=6)
        )
        
        VitalSign.objects.create(
            patient=patients["Aryan"],
            heart_rate=105,
            oxygen_level=94,
            temperature=Decimal("37.8"),
            blood_pressure="132/88",
            timestamp=time_now - datetime.timedelta(hours=2)
        )

        # Now seed the critical vitals for Aryan that the user saw:
        # Heart Rate: 134, Oxygen Level: 87%, Temperature: 38.5, BP: 145/95
        critical_vitals = VitalSign.objects.create(
            patient=patients["Aryan"],
            heart_rate=134,
            oxygen_level=87,
            temperature=Decimal("38.50"),
            blood_pressure="145/95",
            timestamp=time_now - datetime.timedelta(minutes=15)
        )

        # 3. Alerts
        # Active Critical Alert for Aryan's vitals
        Alert.objects.create(
            title="Critical Vitals Detected",
            message=f"Patient {patients['Aryan'].user.username} has critical vitals: HR {critical_vitals.heart_rate}, O2 {critical_vitals.oxygen_level}%",
            alert_type="critical",
            is_resolved=False
        )

        # A resolved alert
        Alert.objects.create(
            title="Slight Fever Detected",
            message=f"Patient {patients['john_doe'].user.username} has elevated temperature: Temp 38.1°C",
            alert_type="warning",
            is_resolved=True
        )

        # Standard Info alert
        Alert.objects.create(
            title="System Initialization",
            message="Database monitor checks completed. All vitals telemetry streams connected.",
            alert_type="info",
            is_resolved=False
        )

    def create_inventory(self):
        # 1. Medicines
        para = Inventory.objects.create(
            item_name="Paracetamol 500mg Tablets",
            category="Medicine",
            quantity=1200,
            threshold=200,
            unit="Tablets",
            expiry_date=timezone.now().date() + datetime.timedelta(days=365),
            batch_number="B-PAR908",
            supplier="Apex Pharmaceuticals",
            manufacturer="GlaxoSmith"
        )

        amox = Inventory.objects.create(
            item_name="Amoxicillin 250mg Capsules",
            category="Medicine",
            quantity=80, # Below threshold!
            threshold=150,
            unit="Capsules",
            expiry_date=timezone.now().date() + datetime.timedelta(days=120),
            batch_number="B-AMX402",
            supplier="Apex Pharmaceuticals",
            manufacturer="Astellas"
        )

        # 2. ICU Supplies
        vent = Inventory.objects.create(
            item_name="ICU Ventilator Tubing Set",
            category="ICU Supply",
            quantity=45,
            threshold=15,
            unit="Sets",
            expiry_date=timezone.now().date() + datetime.timedelta(days=730),
            batch_number="B-VENT12",
            supplier="MedTech Solutions",
            manufacturer="Drager"
        )

        # 3. Emergency items
        oxy = Inventory.objects.create(
            item_name="Portable Oxygen Cylinder 10L",
            category="Emergency",
            quantity=3, # Below threshold! Low stock!
            threshold=8,
            unit="Cylinders",
            batch_number="B-OXY77",
            supplier="GasTech Industries",
            manufacturer="Linde"
        )

        # Stock transactions
        StockTransaction.objects.create(
            item=para,
            txn_type="Restock",
            quantity=1500,
            notes="Bulk monthly replenishment."
        )
        StockTransaction.objects.create(
            item=para,
            txn_type="Issue",
            quantity=300,
            notes="Issued to emergency ward pharmacy."
        )

        StockTransaction.objects.create(
            item=amox,
            txn_type="Issue",
            quantity=70,
            notes="Dispensed for outpatient prescription orders."
        )

        StockTransaction.objects.create(
            item=oxy,
            txn_type="Return",
            quantity=1,
            notes="Returned unused from ambulatory vehicle."
        )
