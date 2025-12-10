# Medical Appointment System

A comprehensive web-based platform for managing medical appointments, connecting patients with doctors, and providing a community Q&A forum.

**Built by HIDE STUDENTS:**
- Rayen Abid
- Omar Agrebi
- Mazen Fehri
- Razi Hmaied
- Rayen Zaibi

---

## 🚀 Features

### For Patients
- **Search Doctors**: Filter by specialty and find top-rated professionals.
- **Book Appointments**: View available slots and book instantly.
- **Interactive Map**: View doctor locations on a map.
- **Community Q&A**: Ask medical questions and get answers from doctors.
- **Manage Dashboard**: View upcoming and past appointments.

### For Doctors
- **Manage Availability**: Set available time slots for appointments.
- **Appointment Dashboard**: View and manage patient bookings.
- **Notifications**: Real-time alerts for new bookings and cancellations.
- **Q&A Participation**: Answer patient questions to build reputation.

### For Admins
- **User Management**: Edit and delete users.
- **Content Moderation**: Edit and delete community questions and answers.
- **System Overview**: View platform statistics.

---

## 🛠️ Technology Stack

- **Frontend**: React (Vite, TypeScript, Tailwind CSS)
- **Backend**: Python (Flask)
- **Database**: SQLite (Persistent storage)
- **Containerization**: Docker & Docker Compose

---

## 📦 Quick Start with Docker

The easiest way to run the application is using Docker.

### Prerequisites
- Docker Desktop installed and running.

### 1. Build and Start
Run the following command in the project root:

```bash
docker-compose up
```

This will start both the backend and frontend services.

### 2. Access the Application
- **Frontend**: [http://localhost](http://localhost) (or http://localhost:80)
- **Backend API**: [http://localhost:5000](http://localhost:5000)

### 3. Stop the Application
Press `Ctrl+C` in the terminal or run:

```bash
docker-compose down
```

---

## 💻 Development Setup (Manual)

If you prefer to run without Docker or for local development:

### Backend
1. Navigate to `backend/`:
   ```bash
   cd backend
   ```
2. Create virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run server:
   ```bash
   python app.py
   ```

### Frontend
1. Navigate to `frontflow-studio-main/`:
   ```bash
   cd frontflow-studio-main
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Run dev server:
   ```bash
   npm run dev
   ```

---

## 📚 API Documentation

### Authentication
- `POST /api/register/patient` - Register new patient
- `POST /api/register/doctor` - Register new doctor
- `POST /api/login` - User login

### Patients
- `GET /api/patients/doctors` - LIST all doctors
- `POST /api/patients/appointments` - Book appointment
- `GET /api/patients/:id/appointments` - View my appointments

### Doctors
- `GET /api/doctors/:id/dashboard` - Doctor stats
- `POST /api/doctors/:id/availability` - Add time slots
- `GET /api/doctors/:id/appointments` - View patient bookings

### Community
- `GET /api/community/questions` - List questions
- `POST /api/community/questions` - Ask question
- `POST /api/community/answers` - Answer question

---

## 🔒 Admin Credentials

After running the system for the first time (if seeded):

- **Admin Email**: `admin@medibook.com`
- **Password**: `password123`

---

## 🤝 Contributing

This project is an educational project created by students from HIDE.
