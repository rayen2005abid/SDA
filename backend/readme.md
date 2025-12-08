# 🏥 Medical Appointment System - Backend

## 📁 Project Structure

```
backend/
├── models.py          # Domain classes (User, Patient, Doctor, Appointment, etc.)
├── database.py        # In-memory data storage (replace with PostgreSQL later)
├── app.py             # Flask application with all API routes
├── auth.py            # Authentication and validation logic
├── seed_data.py       # Sample data for testing
├── requirements.txt   # Python dependencies
└── README.md          # This file
```

## 🏗️ Architecture

This project uses **3-Tier (Layered) Architecture**:

```
┌─────────────────────────────────────┐
│  Presentation Tier (Frontend)      │
│  React.js - Not in this folder     │
└────────────┬────────────────────────┘
             │ HTTP/REST API (JSON)
┌────────────▼────────────────────────┐
│  Business Logic Tier (Backend)     │
│  - models.py (Domain objects)      │
│  - app.py (API routes)             │
│  - auth.py (Security logic)        │
└────────────┬────────────────────────┘
             │ Function calls
┌────────────▼────────────────────────┐
│  Data Tier (Storage)               │
│  - database.py (CRUD operations)   │
│  - In-memory dictionaries          │
└─────────────────────────────────────┘
```

## 🚀 Getting Started

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Add Sample Data (Optional)

```bash
python seed_data.py
```

This creates:
- 4 doctors with locations and time slots
- 2 sample patients
- Test credentials for login

### 3. Run the Server

```bash
python app.py
```

Server will start on: **http://localhost:5000**

## 📡 API Endpoints

### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/register/patient` | Register a new patient |
| POST | `/api/register/doctor` | Register a new doctor |
| POST | `/api/login` | Login (patient or doctor) |

### Patient Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/patients/doctors` | Get list of all doctors |
| GET | `/api/patients/doctors/map` | Get doctors with location data |
| GET | `/api/patients/doctors/:id` | Get doctor details |
| GET | `/api/patients/doctors/:id/slots` | Get available time slots |
| POST | `/api/patients/appointments` | Book an appointment |
| GET | `/api/patients/:id/appointments` | Get patient's appointments |
| DELETE | `/api/patients/appointments/:id` | Cancel appointment |
| POST | `/api/patients/reviews` | Submit a review |

### Doctor Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/doctors/:id/availability` | Add time slots |
| GET | `/api/doctors/:id/availability` | Get doctor's schedule |
| DELETE | `/api/doctors/availability/:slot_id` | Delete time slot |
| GET | `/api/doctors/:id/appointments` | Get doctor's appointments |
| GET | `/api/doctors/:id/dashboard` | Get dashboard stats |
| PUT | `/api/doctors/:id/location` | Update location |

### Utility

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| POST | `/api/reset` | Reset database (testing only) |

## 📝 Example API Requests

### Register a Patient

```bash
POST http://localhost:5000/api/register/patient
Content-Type: application/json

{
  "email": "john@email.com",
  "password": "password123",
  "name": "John Doe"
}
```

### Login

```bash
POST http://localhost:5000/api/login
Content-Type: application/json

{
  "email": "john@email.com",
  "password": "password123"
}
```

### Get Doctors for Map

```bash
GET http://localhost:5000/api/patients/doctors/map
```

Response:
```json
[
  {
    "id": 1,
    "name": "Dr. Ahmed Ben Ali",
    "specialty": "Cardiology",
    "rating": 4.5,
    "latitude": 36.8065,
    "longitude": 10.1815,
    "clinic_name": "Central Cardiology Clinic",
    "address": "Avenue Habib Bourguiba, Tunis 1000"
  }
]
```

### Book an Appointment

```bash
POST http://localhost:5000/api/patients/appointments
Content-Type: application/json

{
  "patient_id": 1,
  "doctor_id": 1,
  "timeslot_id": 1,
  "notes": "First consultation"
}
```

## 🎓 OOP Concepts Demonstrated

### 1. Inheritance
```python
class User:  # Base class
    def __init__(self, id, email, password, name, role):
        # Common attributes

class Patient(User):  # Inherits from User
    def __init__(self, id, email, password, name):
        super().__init__(id, email, password, name, role='patient')

class Doctor(User):  # Inherits from User
    def __init__(self, id, email, password, name, specialty):
        super().__init__(id, email, password, name, role='doctor')
```

### 2. Encapsulation
```python
class TimeSlot:
    def __init__(self, id, doctor_id, date, start_time, end_time):
        self.is_available = True  # Private state
    
    def book(self):  # Public method
        if not self.is_available:
            raise Exception("Slot already booked!")
        self.is_available = False
```

### 3. Polymorphism
```python
class Doctor(User):
    def to_dict(self):  # Override parent method
        data = super().to_dict()
        data['specialty'] = self.specialty  # Add doctor-specific fields
        return data
```

### 4. Association
```python
class Appointment:
    def __init__(self, id, patient_id, doctor_id, timeslot_id):
        # Appointment connects Patient and Doctor
        self.patient_id = patient_id
        self.doctor_id = doctor_id
```

### 5. Composition
```python
class Doctor:
    def __init__(self, ...):
        self.timeslots = []  # Doctor "has" TimeSlots
        self.reviews = []    # Doctor "has" Reviews
```

## 🔧 Configuration

### Environment Variables (Optional)

Create a `.env` file:

```
FLASK_ENV=development
DATABASE_URL=postgresql://user:pass@localhost:5432/appointment_db
SECRET_KEY=your-secret-key-here
```

## 🧪 Testing

Test endpoints using:
- **Postman**: Import the API endpoints
- **curl**: Command-line testing
- **Browser**: GET requests only

Example with curl:
```bash
curl -X GET http://localhost:5000/api/health
```

## 🔒 Security Notes

⚠️ **For Learning Purposes Only**:
- Passwords use simple SHA-256 (use bcrypt in production)
- No JWT tokens (add in production)
- No input sanitization (add validation)
- No rate limiting (add middleware)
- CORS allows all origins (restrict in production)

## 📊 Database

Currently uses **in-memory storage** (Python dictionaries):
- ✅ Simple for learning
- ✅ No setup required
- ❌ Data lost on restart
- ❌ Not for production

**For production**, replace `database.py` with:
- PostgreSQL with SQLAlchemy
- MySQL with SQLAlchemy
- MongoDB with PyMongo

## 🗺️ Google Maps Integration

The backend provides location data for the frontend map:

1. Doctors register with `latitude` and `longitude`
2. `/api/patients/doctors/map` endpoint returns location data
3. Frontend uses Google Maps API to display markers

## 📱 Frontend Integration

This backend serves a React frontend (not included in this folder).

Frontend should:
1. Call API endpoints using `fetch()` or `axios`
2. Store user data in state/context
3. Handle authentication tokens
4. Display responses to users

## 🎯 Next Steps

For production deployment:
1. Replace in-memory storage with PostgreSQL
2. Add JWT authentication
3. Implement proper password hashing (bcrypt)
4. Add input validation and sanitization
5. Implement email notifications
6. Add API rate limiting
7. Set up proper CORS policies
8. Add logging and monitoring
9. Write unit tests
10. Add API documentation (Swagger)

## 👥 Test Credentials

After running `seed_data.py`:

**Doctors:**
- `dr.ahmed@clinic.com` / `password123` (Cardiology)
- `dr.fatima@hospital.com` / `password123` (Pediatrics)
- `dr.karim@dental.com` / `password123` (Dentistry)
- `dr.leila@clinic.com` / `password123` (General Practice)

**Patients:**
- `patient1@email.com` / `password123`
- `patient2@email.com` / `password123`

## 📄 License

This project is for educational purposes only.

## 🤝 Contributing

This is a learning project. Feel free to:
- Add more features
- Improve the code
- Fix bugs
- Add documentation

---

**Built with ❤️ for learning Software Design and Architecture**
