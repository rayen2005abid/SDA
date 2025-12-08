# Quick Start Guide - Doctor vs Patient Roles

## 🚀 Getting Started

### Step 1: Start the Backend
```powershell
cd c:\Users\Mazen\Desktop\SDA\backend
python app.py
```
You should see:
```
🏥 Medical Appointment System API
==================================================
Server running on: http://localhost:5000
✓ Seed data loaded successfully
```

### Step 2: Start the Frontend
```powershell
cd c:\Users\Mazen\Desktop\SDA\frontflow-studio-main
npm run dev
```
You should see:
```
  ➜  Local:   http://localhost:5173/
```

### Step 3: Open in Browser
Navigate to `http://localhost:5173/`

---

## 👨‍⚕️ Test Doctor Flow

### Login as Doctor
1. Click "Sign In" button in header
2. Use credentials:
   - **Email:** `dr.ahmed@clinic.com`
   - **Password:** `password123`
3. Click "Sign In"

### Expected Behavior
- ✅ Redirect to `/dashboard` (doctor dashboard)
- ✅ Header shows "My Dashboard" instead of "Find Doctors"
- ✅ See statistics cards (Total, Pending, Confirmed, Completed)
- ✅ See appointment list with patient information
- ✅ Filter buttons work (All, Pending, Confirmed, Completed)

### Test Doctor Actions
1. **Confirm an Appointment:**
   - Find an appointment with "Pending" status (yellow badge)
   - Click "[Confirm]" button
   - Status changes to "Confirmed" (green badge)

2. **Complete an Appointment:**
   - Find an appointment with "Confirmed" status
   - Click "[Complete]" button
   - Status changes to "Completed" (blue badge)

3. **Cancel an Appointment:**
   - Click "[Cancel]" on any active appointment
   - Appointment disappears from list

### Logout
- Click "Logout" button
- Returns to home page

---

## 🧑‍🤝‍🧑 Test Patient Flow

### Register as Patient (or Login with Existing)
**Option A: Login with existing account**
1. Click "Sign In"
2. Use credentials:
   - **Email:** `patient1@email.com`
   - **Password:** `password123`

**Option B: Register new patient**
1. Click "Get Started"
2. Select "Register" tab
3. Leave "Patient" selected (default)
4. Fill in Name, Email, Password
5. Click "Sign Up"

### Expected Behavior
- ✅ Redirect to `/doctors` (find doctors page)
- ✅ Header shows "Find Doctors" and "My Appointments" links
- ✅ "My Dashboard" link is NOT shown
- ✅ See list of doctors with ratings

### Book an Appointment
1. Click on a doctor card
2. Redirects to `/doctors/{id}` (doctor detail page)
3. Select a time slot
4. Add optional notes
5. Click "Book Appointment"

### View Appointments
1. Click "My Appointments" in header
2. See two view options at top:
   - **Calendar** - Month view with colored dots
   - **Timeline** - Chronological list view
3. Click buttons to toggle between views
4. Navigation arrows to browse months (calendar view)
5. Cancel button to remove appointments

---

## 🔑 Test Credentials Reference

### Doctors (Use for dashboard testing)
```
1. Dr. Ahmed Ben Ali (Cardiology)
   Email: dr.ahmed@clinic.com
   Password: password123

2. Dr. Fatima Mansour (Pediatrics)
   Email: dr.fatima@hospital.com
   Password: password123

3. Dr. Karim Trabelsi (Dentistry)
   Email: dr.karim@dental.com
   Password: password123

4. Dr. Leila Bouaziz (General Practice)
   Email: dr.leila@clinic.com
   Password: password123
```

### Patients (Use for booking testing)
```
1. Ali Bouazizi
   Email: patient1@email.com
   Password: password123

2. Sara Trabelsi
   Email: patient2@email.com
   Password: password123
```

---

## 📱 Test Scenarios

### Scenario 1: Complete Patient Journey
```
1. Login as patient1@email.com
2. Browse doctors on /doctors page
3. Click on a doctor
4. Select a time slot
5. Add notes (optional)
6. Click "Book Appointment"
7. Click "My Appointments" in header
8. See appointment in calendar/timeline
9. Toggle between views
10. Try cancel button (or leave it)
11. Logout
```

### Scenario 2: Complete Doctor Journey
```
1. Login as dr.ahmed@clinic.com
2. See doctor dashboard with stats
3. View all appointments
4. Filter by "Pending" status
5. Confirm a pending appointment
6. Filter by "Confirmed" status
7. Complete the appointment
8. Filter by "All" to see completed
9. View appointment details
10. Logout
```

### Scenario 3: Role-Based Navigation
```
Patient Login:
- Header shows: Home | Find Doctors | About | My Appointments | Name | Logout
- Can navigate to /doctors (find doctors)
- Can navigate to /appointments (my bookings)
- Cannot see /dashboard (redirects if manual URL)

Doctor Login:
- Header shows: Home | About | My Dashboard | Name | Logout
- "Find Doctors" link is HIDDEN
- Can navigate to /dashboard
- Cannot book appointments
```

---

## 🔍 Troubleshooting

### Issue: Doctor login redirects to /doctors instead of /dashboard
- **Solution:** Clear browser localStorage
  1. Open DevTools (F12)
  2. Go to "Application" tab
  3. Click "Local Storage"
  4. Delete the localhost entry
  5. Refresh and login again

### Issue: "Appointments not loading" error in dashboard
- **Verify backend is running:** Check `http://localhost:5000/api/health`
- **Check browser console:** Open DevTools → Console tab for errors
- **Verify doctor ID:** Make sure logged-in doctor ID matches database

### Issue: Confirm/Complete buttons don't work
- **Check backend endpoints:** Verify `PUT /api/appointments/<id>/confirm` exists
- **Check network tab:** DevTools → Network → see if request is being sent
- **Check response:** Should return 200 status with updated appointment

### Issue: Header navigation not updating
- **Solution:** Refresh the page after login
- **Check localStorage:** Verify `user` object has `role` field set

---

## 🧪 Validation Checklist

After implementing, verify:
- [ ] Doctor can login and see dashboard (not doctor list)
- [ ] Doctor can confirm pending appointments
- [ ] Doctor can complete confirmed appointments
- [ ] Doctor can cancel appointments
- [ ] Doctor dashboard shows correct statistics
- [ ] Filter buttons work on dashboard
- [ ] Patient can still login and book
- [ ] Patient sees "My Appointments" link (doctor doesn't)
- [ ] Header navigation differs between roles
- [ ] Mobile navigation works for both roles
- [ ] Logout works and clears user data

---

## 📊 Key Differences

| Feature | Patient | Doctor |
|---------|---------|--------|
| Login redirect | `/doctors` | `/dashboard` |
| Main action | Browse & book | Manage appointments |
| Header shows | "Find Doctors" | "My Dashboard" |
| Can see | Doctor list, appointments | Only their appointments |
| Can do | Book, cancel | Confirm, complete, cancel |
| Dashboard page | Calendar/Timeline view | Stats + cards + filters |
| Date access | View only | Can interact with |

---

## 🎉 You're All Set!

The system now has complete role-based separation:
- ✅ Doctors get their own dashboard
- ✅ Patients still have their booking flow
- ✅ Navigation is role-aware
- ✅ All APIs are properly integrated
- ✅ Both flows are fully functional

Enjoy testing! 🚀
