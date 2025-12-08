# Priority Implementation Guide

## 🔴 CRITICAL - Must Implement (Blocks 4 Requirements)

### 1. Doctor Notification System
**Affects:** FR6, FR13, UC4, UC6, UC7

**What's Missing:**
- When patient books appointment → doctor should be notified
- When patient cancels appointment → doctor should be notified
- When doctor confirms/completes → patient should be notified

**Current State:**
- Frontend shows toast notifications to user who triggered action
- No backend notification system exists

**Implementation (Backend):**
```python
# Add notification model
class Notification:
    def __init__(self, user_id, type, message, appointment_id=None):
        self.user_id = user_id
        self.type = type  # 'booking', 'cancellation', 'confirmation', 'completion'
        self.message = message
        self.appointment_id = appointment_id
        self.read = False

# Add to database
notifications = {}  # {notification_id: Notification}

# Add endpoints
@app.route('/api/notifications/<int:user_id>', methods=['GET'])
def get_notifications(user_id):
    # Return all unread notifications for user
    pass

@app.route('/api/notifications/<int:notification_id>/read', methods=['PUT'])
def mark_notification_read(notification_id):
    pass
```

**Implementation (Frontend):**
- Add notification badge to header
- Show notification list in sidebar
- Fetch notifications on dashboard load
- Mark as read when viewed

**Effort:** 2-3 hours

---

### 2. Doctor Availability Management UI
**Affects:** FR7, FR8, UC2

**What's Missing:**
- Doctor has no UI to add/remove time slots
- Backend API exists but is not connected to frontend

**Current State:**
- Seed data has slots, but no admin panel for doctors
- Backend endpoints work: POST/DELETE timeslots would need to be added

**Implementation:**
Create a new page: `src/pages/ManageAvailability.tsx`

```typescript
export default function ManageAvailability() {
  // Display calendar with existing slots
  // Form to add new slots: date, start_time, end_time
  // Delete button for each slot
  
  const handleAddSlot = async (date, startTime, endTime) => {
    // POST /api/doctors/{id}/timeslots
  }
  
  const handleDeleteSlot = async (slotId) => {
    // DELETE /api/doctors/timeslots/{slotId}
  }
}
```

Add to header navigation:
- Doctor sees "Manage Availability" link
- Patient doesn't see it

**Backend APIs Needed:**
```python
@app.route('/api/doctors/<int:doctor_id>/timeslots', methods=['POST'])
def create_timeslot(doctor_id):
    # Add new slot for doctor
    pass

@app.route('/api/timeslots/<int:slot_id>', methods=['DELETE'])
def delete_timeslot(slot_id):
    # Delete slot, handle appointments
    pass
```

**Effort:** 3-4 hours

---

## 🟡 IMPORTANT - Should Implement (Blocks 2 Requirements)

### 3. Rescheduling Logic & Notifications
**Affects:** FR11, UC7, UC8

**What's Missing:**
- When doctor cancels a slot with appointments, system doesn't notify patients
- No automatic rescheduling
- No alternative suggestions

**Approach:**
When doctor deletes slot with appointments:
1. Find all appointments on that slot
2. Send notification to each patient
3. Suggest alternative doctors with similar specialty + availability
4. Patient can accept alternative or request manual handling

**Implementation:**
```python
# When deleting slot with appointments:
@app.route('/api/timeslots/<int:slot_id>', methods=['DELETE'])
def delete_timeslot(slot_id):
    slot = db.get_timeslot_by_id(slot_id)
    appointments = [apt for apt in db.appointments.values() 
                    if apt.timeslot_id == slot_id]
    
    for apt in appointments:
        # Mark appointment as needing reschedule
        apt.status = 'rescheduling_needed'
        
        # Create notification for patient
        # Find alternative slots/doctors
        alternatives = find_alternatives(
            apt.doctor_id, 
            slot.date, 
            apt.patient_id
        )
        # Notify patient of alternatives
```

**Effort:** 4-5 hours

---

### 4. Recommendation Engine
**Affects:** FR12, UC9

**What's Missing:**
- No algorithm to suggest alternatives
- No search for similar doctors

**Simple Implementation:**
```python
def find_alternatives(original_doctor_id, date, patient_id, max_results=3):
    original_doctor = db.get_doctor_by_id(original_doctor_id)
    specialty = original_doctor.specialty
    
    # Find other doctors with same specialty
    similar_doctors = [d for d in db.doctors.values() 
                       if d.specialty == specialty and d.id != original_doctor_id]
    
    # Find available slots for those doctors
    alternatives = []
    for doctor in similar_doctors:
        slots = doctor.get_available_slots()
        for slot in slots:
            if slot.date == date or is_nearby_date(slot.date, date):
                alternatives.append({
                    'doctor': doctor.to_dict(),
                    'slot': slot.to_dict()
                })
                if len(alternatives) >= max_results:
                    return alternatives
    
    return alternatives
```

**Effort:** 2-3 hours

---

## 🟢 OPTIONAL - Nice to Have

### 5. Email/SMS Notifications
**Would enhance:** FR13, NFR4

**Current:** Toast notifications only (in-app)
**Option:** Add email service (Twilio, SendGrid)

**Effort:** 3-4 hours (depends on service choice)

---

### 6. AI Conversational Assistant
**Would enhance:** FR14, UC10 (optional features)

**Approach:**
Use OpenAI API or similar LLM with prompt engineering:
```
"You are a medical appointment assistant. Help users:
- Search for doctors
- Book appointments
- Cancel appointments
- View appointments
- Manage availability (if doctor)

Always validate requests through these endpoints:
- GET /api/patients/doctors (search)
- POST /api/patients/appointments (book)
- DELETE /api/patients/appointments (cancel)
- etc.

Respond in natural language with confirmations."
```

**Implementation Location:**
- Add chat widget to bottom-right of UI
- Use LangChain or custom prompt engineering
- All actions pass through existing APIs

**Effort:** 4-6 hours

---

## 📅 Recommended Implementation Order

### Week 1 - Critical Features
1. **Day 1-2:** Doctor Notification System
   - Backend model + endpoints
   - Frontend notification badge + list
   
2. **Day 3-5:** Doctor Availability Management UI
   - ManageAvailability page
   - Add/delete slot functionality
   - Integrate with header navigation

### Week 2 - Important Features
3. **Day 6-7:** Rescheduling Logic
   - Delete slot logic enhancement
   - Alternative finding algorithm
   
4. **Day 8-9:** Recommendation Engine
   - Search algorithm
   - Integration with rescheduling

### Week 3+ - Optional Features
5. **Day 10+:** Email Notifications (if desired)
6. **Day 11+:** AI Assistant (if desired)

---

## 📊 Impact Analysis

| Feature | Implementation | Impact | Effort | Priority |
|---------|-----------------|--------|--------|----------|
| Doctor Notifications | Medium | HIGH - Enables FR6, FR13 | 2-3h | CRITICAL |
| Availability Manager | Medium | HIGH - Enables FR7, FR8 | 3-4h | CRITICAL |
| Rescheduling | High | MEDIUM - Enables FR11 | 4-5h | IMPORTANT |
| Recommendations | Medium | MEDIUM - Enables FR12 | 2-3h | IMPORTANT |
| Email/SMS | High | LOW - Nice to have | 3-4h | OPTIONAL |
| AI Assistant | High | LOW - Nice to have | 4-6h | OPTIONAL |

---

## Completion Checklist

After implementing all critical + important:
- [ ] All 14 functional requirements met (or marked optional)
- [ ] All 10 non-functional requirements met
- [ ] All 10 use cases implemented
- [ ] All 9 system constraints enforced
- [ ] System ready for academic submission OR production deployment

---

## Current Score: 34/43 (79%)
**Target Score: 42/43 (98%)** with critical + important implementations
