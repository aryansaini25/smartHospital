# SmartHospital 

> A full-stack hospital management system built with **Django REST Framework** and a **vanilla HTML/CSS/JS** frontend — featuring real-time monitoring, AI-assisted diagnostics, role-based dashboards, billing, inventory, bed management, and much more.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.2-092E20?style=flat-square&logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/DRF-JWT-red?style=flat-square&logo=django&logoColor=white)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

---

##  Features

###  Authentication & Roles
- JWT-based login/register with token auto-refresh
- Three role-based dashboards: **Admin**, **Doctor**, **Patient**
- Secure logout and session management

###  Admin Dashboard
| Feature | Description |
|---|---|
| **Overview** | Real-time KPIs — patients, doctors, specializations, active slots |
| **Live Monitoring** | Emergency alerts, bed occupancy grid, inventory status, patient vitals feed |
| **Patients** | Full patient registry with search |
| **Doctors** | Staff directory with specialization, experience, and fee details |
| **Staff** | Doctor creation, department management, shift assignment |
| **Scheduling** | FullCalendar drag-and-drop shift scheduler with bulk generation |
| **Revenue** | Billing KPIs, monthly bar chart, invoice status donut, payment breakdown |
| **Inventory** | Medicine/supply stock management with low-stock alerts and restock actions |
| **Beds** | Ward occupancy bars, bed registry, patient assignment & transfer |

###  Doctor Dashboard
- Personal profile and availability management
- Appointment list with queue token view
- Prescription writing
- Billing and invoice generation
- Shift overview

###  Patient Dashboard
- Profile management
- Doctor discovery and appointment booking
- My appointments with status tracking
- Prescription view
- Bill/invoice download

###  AI Module
- Hugging Face integration for intelligent diagnostics assistance
- Emergency alert generation from vitals

---

##  Project Structure

```
smart_hospital/
├── accounts/           # Custom User model, JWT auth, registration
├── ai_module/          # Hugging Face AI integration
├── appointments/       # Appointment, QueueToken, Prescription models
├── billing/            # Bill, Payment, Revenue summary
├── config/             # Django settings, root URL configuration
├── doctors/            # Doctor, Availability, LeaveRequest models
├── frontend/           # HTML template serving views
├── monitoring/         # VitalSign, Bed, Inventory, Alert models
├── patients/           # Patient, MedicalRecord, Admission models
├── scratch/            # Utility scripts (seeders, one-off scripts)
├── staff/              # Department, Shift, PerformanceMetric models
├── static/
│   ├── css/style.css   # Global design system
│   └── js/app.js       # Auth helpers, tab system, toast, sidebar
├── templates/
│   ├── base.html                # Shared layout (sidebar, topbar, JS)
│   ├── dashboard_admin.html     # Admin SPA dashboard
│   ├── dashboard_doctor.html    # Doctor SPA dashboard
│   ├── dashboard_patient.html   # Patient SPA dashboard
│   ├── login.html
│   ├── register.html
│   └── home.html
├── .env                # Environment variables (not committed)
├── .env.example        # Template for environment variables
├── manage.py
└── requirements.txt
```

---

##  Getting Started

### Prerequisites
- Python 3.11+
- pip

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/smart_hospital.git
cd smart_hospital
```

### 2. Create and activate virtual environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
```bash
cp .env.example .env
```
Edit `.env` and fill in your values:
```env
SECRET_KEY=your-very-secret-django-key
DEBUG=True
HUGGING_FACE_TOKEN=hf_your_token_here
```

### 5. Apply migrations
```bash
python manage.py migrate
```

### 6. (Optional) Seed demo data — Australian hospital theme 🇦🇺
```bash
# Windows
set PYTHONIOENCODING=utf-8
python scratch/seed_australia.py

# macOS / Linux
PYTHONIOENCODING=utf-8 python scratch/seed_australia.py
```

### 7. Run the development server
```bash
python manage.py runserver
```

Visit **http://127.0.0.1:8000** in your browser.

---

##  Demo Credentials

After running the seeder:

| Role | Username | Password | Notes |
|---|---|---|---|
| Admin | `admin` | `admin123` | Full system access |
| Doctor | `dr.olivia.chen` | `doctor123` | Cardiologist, Royal Sydney |
| Doctor | `dr.liam.murphy` | `doctor123` | Neurologist, Royal Sydney |
| Doctor | `dr.noah.patel` | `doctor123` | Emergency Medicine |
| Patient | `james.hartley` | `patient123` | Bondi Beach, NSW |
| Patient | `sofia.rodriguez` | `patient123` | Melbourne, VIC |
| Patient | `ethan.nguyen` | `patient123` | Brisbane, QLD |

> All 10 doctors use `doctor123` · All 20 patients use `patient123`

---

##  API Endpoints

All API routes are prefixed with `/api/`.

| Module | Base Path | Description |
|---|---|---|
| Auth | `/api/accounts/` | Register, login, profile |
| JWT | `/api/token/` | Obtain & refresh JWT tokens |
| Patients | `/api/patients/` | Patient CRUD, records, admissions |
| Doctors | `/api/doctors/` | Doctor profiles, availability |
| Appointments | `/api/appointments/` | Booking, queue, prescriptions |
| Billing | `/api/billing/` | Bills, payments, revenue summary |
| Monitoring | `/api/monitoring/` | Vitals, beds, inventory, alerts |
| Staff | `/api/staff/` | Departments, shifts, performance |

Interactive API docs are available at `/api/swagger/` and `/api/redoc/` (if drf-yasg is installed).

---

##  Tech Stack

| Layer | Technology |
|---|---|
| **Backend** | Django 5.2, Django REST Framework |
| **Auth** | SimpleJWT (Bearer tokens) |
| **Database** | SQLite (dev) — swap to PostgreSQL for production |
| **Frontend** | HTML5, Vanilla CSS, Vanilla JavaScript |
| **Charts** | Chart.js 4 |
| **Calendar** | FullCalendar 6 |
| **Icons** | Font Awesome 6 |
| **Fonts** | Google Fonts — Inter |
| **AI** | Hugging Face Inference API |

---

##  Environment Variables

| Variable | Required | Description |
|---|---|---|
| `SECRET_KEY` | ✅ | Django secret key |
| `DEBUG` | ✅ | `True` for development, `False` for production |
| `HUGGING_FACE_TOKEN` | ⚠️ Optional | Enables AI diagnostic features |

---

##  Installing Dependencies

```bash
pip freeze > requirements.txt   # save current deps
pip install -r requirements.txt # install from file
```

Key packages:
```
Django==5.2
djangorestframework
djangorestframework-simplejwt
django-filter
python-decouple
python-dotenv
drf-yasg
```

---

##  Running the Seeder

The demo seeder (`scratch/seed_australia.py`) populates the database with realistic Australian hospital data:

-  **Royal Sydney Hospital** theme
- 8 clinical departments
- 10 doctors with MBBS/FRACP/FRACS qualifications
- 20 patients from all Australian states & territories
- 40 appointments with prescriptions
- 30 beds across ICU, Emergency, General, Special Care wards
- 25 pharmacy/supply inventory items (Australian suppliers)
- Revenue data with 10% GST
- Emergency alerts and patient vitals

The seeder is **idempotent** — safe to run multiple times; it skips existing records.

---

##  Security Notes

- Never commit your `.env` file — it's listed in `.gitignore`
- Change `SECRET_KEY` before any deployment
- Set `DEBUG=False` in production
- Configure `ALLOWED_HOSTS` for production domains
- Use PostgreSQL and HTTPS in production

---

##  License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

##  Acknowledgements

- [Django](https://djangoproject.com) — The web framework for perfectionists with deadlines
- [Django REST Framework](https://www.django-rest-framework.org) — Powerful and flexible toolkit for building Web APIs
- [FullCalendar](https://fullcalendar.io) — Full-sized drag & drop event calendar
- [Chart.js](https://chartjs.org) — Simple yet flexible JavaScript charting
- [Font Awesome](https://fontawesome.com) — Icon library

---

<p align="center">Made with ❤️ | SmartHospital Management System 🏥</p>
