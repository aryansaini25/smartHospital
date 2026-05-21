# SmartHospital: Full-Stack Hospital Management & Intelligent Triage System
## 🏥 Project Presentation & Viva Preparation Guide

This guide has been custom-crafted to help you present your **SmartHospital** project to your teacher or examiner. It explains every property, architecture detail, and key differentiator of the project so that you can confidently demonstrate it, answer any question, and secure top marks!

---

## 💻 Live Project Link
* **Production URL:** [https://smarthospital-3yxf.onrender.com/](https://smarthospital-3yxf.onrender.com/)
* **Localhost URL:** [http://127.0.0.1:8000](http://127.0.0.1:8000)

---

## 1. Executive Summary & Core Value Proposition

**SmartHospital** is a modern, full-stack hospital management system (HMS) built on a **Service-Oriented Architecture** with a decoupled **Django REST Framework (DRF)** backend API and a high-performance **Vanilla JS Single Page Application (SPA)** frontend. 

### Key Differentiators (What makes this project stand out)
1. **Intelligent Triage (AI Integration):** It uses natural language processing (NLP) zero-shot classification via the **Hugging Face Inference API** to automatically analyze patient symptoms during booking and prioritize urgent cases.
2. **Automated Resource Management:** If the AI detects a `CRITICAL` triage level from symptoms, it automatically searches the database for an available bed and assigns it to the patient.
3. **Robust Security Middleware:** Implements **JWT-based session authentication** (using SimpleJWT) with a custom auto-refresh middleware that intercepts `401 Unauthorized` responses and refreshes the token invisibly.
4. **Real-time Infographics:** Rich visual widgets including **Chart.js** dynamic revenue streams, a **FullCalendar** drag-and-drop shift scheduler, and interactive color-coded ward occupancy grids.

---

## 2. System Architecture & Tech Stack

```mermaid
graph TD
    %% Frontend Layer
    subgraph Frontend [Vanilla Client-Side SPA]
        A[HTML5 & Google Fonts] --> B[Vanilla CSS3 Grid/Flexbox]
        B --> C[Vanilla JS / Application State]
        C --> D[Chart.js 4 - Analytics]
        C --> E[FullCalendar 6 - Scheduler]
        C --> F[Font Awesome 6 - Icons]
    end

    %% Network Layer
    C -->|Secure API Requests with JWT| G[HTTP / REST Endpoints]

    %% Backend Layer
    subgraph Backend [Django REST Framework Core]
        G --> H[JWT Token Auth Middleware]
        H --> I[Django App Views & Routers]
        I --> J[Hugging Face API - Zero-shot BART]
        I --> K[SQLite Database Engine]
    end

    classDef front fill:#e1f5fe,stroke:#0288d1,stroke-width:2px;
    classDef back fill:#efebe9,stroke:#5d4037,stroke-width:2px;
    classDef network fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px;
    class Frontend front;
    class Backend back;
    class G network;
```

### Technology Breakdown

| Component | Technology | Rationale & Advantage |
| :--- | :--- | :--- |
| **Backend Core** | Django 5.2 | High scalability, secure defaults, robust ORM (Object Relational Mapper), built-in admin panel, and rapid development speed. |
| **Web API** | Django REST Framework (DRF) | Delivers robust RESTful endpoints with serializers for clean JSON parsing and role-based permissions. |
| **Authentication** | SimpleJWT (Bearer Tokens) | Stateless JSON Web Token authentication; enhances performance by eliminating server-side session checks. |
| **Database** | SQLite (Dev) | Lightweight and requires zero setup, ideal for development. Easy migration path to PostgreSQL for production. |
| **AI Integration** | Hugging Face API | Utilizes `facebook/bart-large-mnli` zero-shot text classification model. Classifies patient symptoms without needing model retraining. |
| **Frontend Style** | Vanilla CSS3 | Custom-tailored layout with glassmorphic cards, custom HSL palettes, smooth micro-animations, and clean typography. Avoids bulky frameworks. |
| **SPA Logic** | Vanilla Javascript | Single Page Application behavior using dynamic DOM manipulation, a custom tab-based router, and central state tracking. |

---

## 3. Comprehensive Database Schema

The project features a beautifully designed relational database schema organized across 6 independent Django apps:

```mermaid
erDiagram
    USER ||--o| PATIENT : has_profile
    USER ||--o| DOCTOR : has_profile
    USER ||--o| STAFF_PROFILE : has_profile
    USER ||--o{ SHIFT : works
    USER ||--o{ PERFORMANCE_METRIC : evaluated

    DEPARTMENT ||--o{ DOCTOR : employs
    DEPARTMENT ||--o{ SHIFT : schedules

    PATIENT ||--o{ APPOINTMENT : books
    PATIENT ||--o{ VITAL_SIGN : logs
    PATIENT ||--o| BED : occupies
    PATIENT ||--o{ MEDICAL_RECORD : has

    DOCTOR ||--o{ APPOINTMENT : treats
    DOCTOR ||--o{ LEAVE_REQUEST : requests
    DOCTOR ||--o{ AVAILABILITY : sets
    DOCTOR ||--o{ MEDICAL_RECORD : diagnoses

    APPOINTMENT ||--o| QUEUE_TOKEN : queues
    APPOINTMENT ||--o| PRESCRIPTION : has
    APPOINTMENT ||--o| BILL : bills

    BILL ||--o{ PAYMENT : paid_by

    INVENTORY ||--o{ STOCK_TRANSACTION : triggers
```

### Table Property & Field Dictionary

#### 1. accounts (Users & Authentication)
Extends Django's default abstract user structure, utilizing email or username for JWT-based login with role properties (`is_doctor`, `is_patient`, `is_admin`).

#### 2. patients (Patient Profiles & Admissions)
* **Patient:** Represents a patient's clinical file.
  * `patient_id` (CharField, Unique): Custom auto-generated identifier formatted as `PT-XXXXXXXX` (via UUID).
  * `age` (IntegerField) & `gender` (CharField).
  * `blood_group` (CharField) e.g., A+, O-.
  * `address` (TextField) & `medical_history` (TextField).
* **MedicalRecord:** Holds general diagnostics history.
  * `patient` (ForeignKey to Patient) & `doctor` (ForeignKey to Doctor).
  * `diagnosis` (TextField) & `prescription` (TextField).
  * `date_recorded` (DateTimeField, Auto-now-add).
* **Admission:** Tracks inpatient records.
  * `patient` (ForeignKey to Patient) & `bed` (ForeignKey to Bed).
  * `admission_date` (DateTimeField) & `discharge_date` (DateTimeField).
  * `status` (ChoiceField: Admitted, Discharged).

#### 3. doctors (Medical Staff Registry)
* **Doctor:** Core medical practitioner registry.
  * `doctor_id` (CharField, Unique): Formatted as `DR-XXXXXXXX`.
  * `department` (ForeignKey to Department).
  * `specialization` (CharField) & `qualifications` (CharField).
  * `experience` (IntegerField) in years.
  * `consultation_fee` (DecimalField) & `consultation_duration` (IntegerField, minutes).
  * `status` (ChoiceField: Available, Busy, In Surgery, On Leave, Offline).
* **Availability:** Sets weekly timeslots.
  * `doctor` (ForeignKey to Doctor), `day` (CharField, e.g., Monday), `start_time` (TimeField) & `end_time` (TimeField).
* **LeaveRequest:** Doc leave tracker.
  * `doctor` (ForeignKey to Doctor), `start_date` & `end_date`, `status` (ChoiceField: Pending, Approved, Rejected).

#### 4. appointments (Clinic Operations)
* **Appointment:** Connects doctor and patient schedules.
  * `appointment_id` (CharField, Unique): Formatted as `APT-XXXXXXXX`.
  * `patient` (ForeignKey to Patient) & `doctor` (ForeignKey to Doctor).
  * `date` (DateField) & `time` (TimeField).
  * `status` (ChoiceField: pending, confirmed, completed, cancelled).
  * `appointment_type` (ChoiceField: Regular, Follow-up, Emergency).
  * `priority_level` (IntegerField): 0 = Normal, 1 = Urgent, 2 = Emergency. Auto-escalated on "Emergency" booking type.
  * `notes` (TextField): Symptom details processed by AI engine.
* **QueueToken:** Dynamic tokens mapping real-time patient sequences.
  * `appointment` (OneToOneField to Appointment).
  * `token_number` (IntegerField): Sequential daily index per doctor.
  * `status` (ChoiceField: Waiting, In Progress, Completed, Skipped).
  * *Meta-ordering:* Evaluated dynamically based on `-priority_level` and then `token_number`. **Emergency and urgent triage cases automatically jump to the top of the queue!**
* **Prescription:** Doctor output records.
  * `appointment` (OneToOneField to Appointment).
  * `diagnosis` (TextField) & `medicines` (TextField).

#### 5. monitoring (Clinical Vitals, Beds & Stock)
* **VitalSign:** Real-time patient telemetry logs.
  * `patient` (ForeignKey to Patient).
  * `heart_rate` (IntegerField), `oxygen_level` (IntegerField), `temperature` (DecimalField), `blood_pressure` (CharField, e.g., 120/80).
* **Bed:** Hospital bed occupancy inventory.
  * `bed_number` (CharField, Unique, e.g., B-101).
  * `bed_type` (ChoiceField: icu, general, emergency, special_care).
  * `status` (ChoiceField: available, occupied, reserved, maintenance).
  * `room_number`, `ward` (Ward name), and `floor`.
  * `is_occupied` (BooleanField) & `patient` (OneToOneField to Patient).
* **Inventory:** Medicine & ICU equipment tracker.
  * `item_name` (CharField) & `category` (Medicine, ICU Supply, Emergency, etc.).
  * `quantity` (IntegerField) & `threshold` (IntegerField, trigger point for restock).
  * `supplier` (CharField) & `expiry_date` (DateField).
* **Alert:** Real-time emergency pulse board.
  * `title` (CharField), `message` (TextField), `alert_type` (critical, warning, info).
  * `is_resolved` (BooleanField).

#### 6. billing (Finance & Revenue)
* **Bill:** Comprehensive invoice records.
  * `appointment` (OneToOneField to Appointment).
  * `invoice_number` (CharField, Unique): Auto-generated as `INV-YYYYMMDD-XXXXXX`.
  * `consultation_fee`, `medicine_charges`, `other_charges`, `discount`, `tax_rate` (for Australian data, automatically includes 10% GST).
  * `total_amount` (DecimalField): Dynamically calculated on `save()` as `(Subtotal - Discount) * (1 + Tax Rate / 100)`.
  * `status` (Pending, Partial, Paid).
* **Payment:** Individual transaction logs.
  * `bill` (ForeignKey to Bill), `amount_paid` (DecimalField), `payment_method` (Cash, Card, UPI, Online).
  * `status` (Success, Failed, Pending). Automatically updates the master `Bill` status to **Paid** or **Partial** on a successful payment transaction!

---

## 4. Key USP Deep Dive: Intelligent AI Triage & Bed Allocation

One of the highlights of your project is the **Hybrid Triage Engine** (`monitoring/utils.py`). Explain this step-by-step to your teacher:

```mermaid
flowchart TD
    A[Patient Submits Symptom Notes] --> B{Step 1: Run Keyword Check}
    B -- Match found e.g., 'heart attack', 'choking' --> C[Triage Level = CRITICAL]
    B -- No keywords match --> D{Step 2: Is Hugging Face Token present?}
    D -- No --> E[Triage Level = NORMAL]
    D -- Yes --> F[Call zero-shot model BART-large-mnli]
    F --> G{Evaluate Labels & Confidence Score}
    G -- 'emergency' score > 0.6 --> H[Triage Level = CRITICAL]
    G -- 'urgent' score > 0.4 or 'emergency' > 0.3 --> I[Triage Level = WARNING]
    G -- Anything else --> E
    
    C --> J[Create Real-Time System Alert]
    I --> J
    H --> J
    
    C --> K{Is Triage Level CRITICAL?}
    H --> K
    K -- Yes --> L[Search for Bed where is_occupied = False]
    L --> M{Bed Found?}
    M -- Yes --> N[Assign Bed to Patient, mark Bed as OCCUPIED]
    M -- No --> O[Log: Vitals full capacity alert]
    K -- No --> P[Add Patient to regular queue]
```

### The Triage Code in Action (`monitoring/utils.py`)
Explain how the code operates:
1. **Rule-Based Triage (Fast Check):** Instantly matches severe terms (e.g., "chest pain", "breathing problem", "stroke", "poisoning"). If found, it bypasses the network call and triggers a critical warning. This prevents system latency during extreme emergencies.
2. **Zero-Shot Classifier (AI Check):** Employs the `BART-large-mnli` model via Hugging Face. The model classifies the text into `["emergency", "urgent", "normal medical request"]` without needing explicit dataset training.
3. **Automated Admission:** If the status is `CRITICAL`, the system triggers `auto_assign_bed()`. This searches the database for a free bed, links it to the patient profile, marks it as `occupied` in real-time, and flags the hospital admin.

---

## 5. Modern Frontend SPA Architecture

Instead of reloading multiple pages, your web application behaves like a modern SPA (Single Page Application). Let's review how it works:

### 1. Unified CSS Token Design (`static/css/style.css`)
* **Color variables:** Uses harmonious color palettes (`--primary-color: #4F7FFF;`, `--warning-color: #F59E0B;`, `--success-color: #10B981;`).
* **Visual style:** Uses modern typography (Inter), round buttons, cards with shadows, and responsive grid layouts (`grid-template-columns: repeat(auto-fit, minmax(...))`).

### 2. State-Driven Tab Routing
The tab system swaps views in milliseconds by managing elements in the DOM:
```javascript
function initTabs() {
  document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const target = btn.dataset.tab;
      // 1. Deactivate all tabs & panes
      document.querySelectorAll('.tab-btn, .tab-pane, .nav-item').forEach(el => el.classList.remove('active'));
      // 2. Activate current tab & pane
      btn.classList.add('active');
      document.getElementById(target)?.classList.add('active');
      // 3. Load tab-specific API data
      if (typeof loadTabData === 'function') loadTabData(target);
    });
  });
}
```

### 3. JWT Auth Fetch Middleware with Auto-Refresh
This is a sophisticated piece of code in `static/js/app.js` that demonstrates advanced web development skills. Explain this flowchart to your teacher:

```mermaid
sequenceDiagram
    participant User as Browser Client
    participant JS as Custom authFetch()
    participant DRF as Django DRF Backend
    
    User->>JS: Calls API e.g. loadBeds()
    JS->>DRF: GET /api/monitoring/beds/ (Bearer Token)
    Note over DRF: Access token expired!
    DRF-->>JS: HTTP 401 Unauthorized
    
    activate JS
    Note over JS: Intercepts 401 response
    JS->>DRF: POST /api/token/refresh/ (Refresh Token)
    DRF-->>JS: HTTP 200 OK (New Access Token)
    Note over JS: Saves new token in LocalStorage
    
    JS->>DRF: RETRY: GET /api/monitoring/beds/ (New Bearer Token)
    DRF-->>JS: HTTP 200 OK (Bed Data JSON)
    deactivate JS
    JS-->>User: Renders Beds Grid seamlessly!
```

---

## 6. Teacher Q&A / Viva Checklist

Be prepared for the questions your teacher might ask. Here are 15 questions and their answers:

### 💡 General Project Questions

#### Q1: "What is the core purpose of this project?"
* **Answer:** "It is a smart hospital management system designed to streamline patient operations, billing, doctor scheduling, and stock keeping. Its main innovation is integrating zero-shot AI classification to dynamically identify emergency symptoms during patient booking, allowing the hospital to automatically reserve inpatient beds for critical cases."

#### Q2: "Why did you build the frontend using Vanilla JS instead of React or Vue?"
* **Answer:** "Building with Vanilla HTML/CSS/JS shows a strong understanding of fundamental web technologies. It avoids package bloat, compiles instantly, has zero configuration, is incredibly fast, and demonstrates how to build modular SPAs, handle authentication tokens, and build a reactive UI from scratch without relying on external frameworks."

#### Q3: "Explain how role-based dashboards are separated."
* **Answer:** "We use custom permission classes in Django REST Framework (`IsAdmin`, `IsDoctor`, `IsPatient`) to secure the API. The frontend stores the logged-in user's role in `localStorage` upon JWT authentication and serves the corresponding single-page dashboard (`dashboard_admin.html`, `dashboard_doctor.html`, `dashboard_patient.html`) through a Django view."

---

### 🧠 Backend & AI Questions

#### Q4: "What is Zero-Shot Text Classification and why did you choose it?"
* **Answer:** "Zero-shot classification allows a pre-trained language model to classify text into arbitrary labels without any specialized training on our database. We chose it because hospital symptom triage needs high contextual understanding of English, and using Hugging Face's `bart-large-mnli` model allows us to perform high-accuracy medical classification out-of-the-box."

#### Q5: "How does the AI bed allocation system handle a failure or a missing API token?"
* **Answer:** "The triage system is designed as a hybrid. If the Hugging Face API is down, network connectivity is lost, or the token is missing, the code falls back to a high-speed keyword matching engine (`rule_based_check`) to detect emergency keywords, ensuring patient safety is never dependent on external APIs."

#### Q6: "Why did you use SQLite and how would you change it for a production environment?"
* **Answer:** "SQLite is excellent for development because it is serverless, file-based, and zero-configuration. For a production environment, we can seamlessly swap to PostgreSQL by changing the `DATABASES` setting in `config/settings.py` and running the migrations, since Django's ORM abstracts all database-specific queries."

---

### 🎨 Frontend & SPA Questions

#### Q7: "How does the drag-and-drop scheduling system work?"
* **Answer:** "It is integrated using FullCalendar 6. The calendar initializes in the scheduling tab, reads shift logs from `/api/staff/shifts/`, and renders them dynamically. The admin can bulk-generate weekly default shifts or drag items to update hours, which sends an API call back to DRF to update the shift times."

#### Q8: "How does the real-time Vitals Simulator work?"
* **Answer:** "The Admin Dashboard contains a 'Simulate Emergency' button. It sends a POST request to `/api/monitoring/vitals/simulate/`, which picks a random patient, generates mock vital signs (heart rate, O2, BP, temp), and saves them to the DB. If it generates critical values (like oxygen < 90%), it creates an Alert record which displays on the live dashboard feed."

#### Q9: "How do you render the charts and graphs?"
* **Answer:** "We use Chart.js 4. In the Revenue tab, we retrieve billing stats via `/api/billing/revenue/` and initialize a Bar Chart for monthly revenue and a Donut Chart for invoice status distributions (Paid, Pending, Partial). This visualizes the financial health of the hospital instantly."

---

### 🔒 Security & Performance Questions

#### Q10: "What is JWT, and why is it better than Session Authentication for this system?"
* **Answer:** "JWT stands for JSON Web Token. It is stateless: the server signs a token containing the user identity and sends it to the client. The client attaches this token to the `Authorization` header of every API call. This is better for scalable APIs because the server does not need to store or look up active sessions in a database, making it faster and decoupled."

#### Q11: "Explain how your auto-refresh JWT token mechanism works."
* **Answer:** "We wrote a custom Javascript fetch wrapper called `authFetch()`. Whenever a request fails with an HTTP `401 Unauthorized` status (indicating the short-lived access token has expired), the wrapper automatically catches the error, sends a background request to the refresh token endpoint (`/api/token/refresh/`), saves the new access token, and retries the original request. The user experiences absolutely zero interruption."

#### Q12: "How do you protect database models from double-booking or incorrect data inputs?"
* **Answer:** "We enforce validation checks directly in the Django models' `clean()` methods. For example, in the `Appointment` model, the system queries for overlapping bookings for the same doctor at the same date and time. In `Shift` model, it validates that shift start times occur before end times and check for overlapping shifts."

---

### 💼 Operations & Finance Questions

#### Q13: "How does the billing system handle taxes and discounts?"
* **Answer:** "In `billing/models.py`, when a Bill model is saved, the database automatically calculates the subtotal as `consultation_fee + medicine_charges + other_charges - discount`. It then applies the `tax_rate` (e.g., 10% for Australian GST) to calculate the final `total_amount`. Every transaction record automatically updates the outstanding balance."

#### Q14: "How does low-stock alert tracking work in the inventory?"
* **Answer:** "Every inventory item (e.g., medicines, syringes) has a `threshold` level. Whenever stock is issued, the database calculates if the remaining stock is below this threshold. If yes, it automatically inserts a warning alert into the master notification system. If it is an ICU or emergency supply, it automatically marks it as a `critical` low-stock alert."

#### Q15: "How could this application be scaled up to support thousands of active concurrent users?"
* **Answer:** 
  1. Swap the database to PostgreSQL.
  2. Implement **WebSockets (Django Channels)** for the vital signs telemetry, so alerts push instantly instead of relying on frontend interval polling.
  3. Deploy **Celery with Redis** as a background task worker to handle heavy processing (like sending email alerts or processing AI models) asynchronously.
  4. Cache heavy database queries (such as department listing or static doctor profiles) using Redis."

---

## 7. Dynamic Features Checklist (Ready for Demonstration)

Make sure you demonstrate these five features during your presentation:

1. **AI Booking Demonstration:**
   * Log in as a patient (e.g., `james.hartley` / `patient123`).
   * Book an appointment with emergency doctor (`dr.noah.patel`) and write symptom notes like: *"I have acute chest pain radiating down my left arm and I can't breathe."*
   * Log back in as admin (`admin` / `admin123`) and navigate to the **Live Monitoring** tab. Show your teacher the active red **Emergency Alert** showing the patient's symptoms!
   * Scroll down to **Bed Management** and show that the patient was **automatically assigned a bed in the ICU ward** because of their symptoms!
2. **Shift Scheduling Grid:**
   * Go to the **Scheduling** tab on the Admin dashboard. Show the beautiful **FullCalendar** scheduler displaying the active shifts.
   * Demonstrate default shift selection and search filters for doctor shifts.
3. **Financial Telemetry Dashboard:**
   * Click on the **Revenue** tab. Show the beautifully styled Chart.js Bar and Donut graphs.
   * Point out the Collection Rate KPI, Outstanding balances, and dynamic Payment Method breakdowns.
4. **Vitals Telemetry Feed:**
   * Click the **Simulate Emergency** button in the Live Monitoring tab. Show the list updating with new heart rates, oxygen levels, temperatures, and BP, and how critical anomalies trigger instant dashboard warnings!
5. **Inventory Auto-Alerts:**
   * In the **Inventory** tab, show how items fall under 'Low Stock' when they dip below their threshold, and show the 'Add Item' form works seamlessly.

---
<p align="center">Made with ❤️ | Use this guide to ace your project presentation! 🏥🚀</p>
