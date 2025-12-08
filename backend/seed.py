"""
Medical Appointment System - Seed Data
Add sample data for testing
"""

from models import User, Doctor, Patient, TimeSlot
import database as db
import auth


def seed_doctors():
    """Add sample doctors with locations"""
    
    # Doctor 1 - Cardiologist in Tunis
    doctor1 = Doctor(
        id=None,
        email='dr.ahmed@clinic.com',
        password=auth.hash_password('password123'),
        name='Dr. Ahmed Ben Ali',
        specialty='Cardiology'
    )
    doctor1.set_location(
        latitude=36.8065,
        longitude=10.1815,
        address='Avenue Habib Bourguiba, Tunis 1000',
        clinic_name='Central Cardiology Clinic'
    )
    doctor1.rating = 4.5
    doctor1.total_reviews = 28
    db.save_user(doctor1)
    
    # Add some timeslots for doctor1
    slots = [
        TimeSlot(None, doctor1.id, '2024-12-15', '09:00', '10:00'),
        TimeSlot(None, doctor1.id, '2024-12-15', '10:00', '11:00'),
        TimeSlot(None, doctor1.id, '2024-12-15', '14:00', '15:00'),
        TimeSlot(None, doctor1.id, '2024-12-16', '09:00', '10:00'),
    ]
    for slot in slots:
        db.save_timeslot(slot)
        doctor1.add_timeslot(slot)
    
    # Doctor 2 - Pediatrician
    doctor2 = Doctor(
        id=None,
        email='dr.fatima@hospital.com',
        password=auth.hash_password('password123'),
        name='Dr. Fatima Mansour',
        specialty='Pediatrics'
    )
    doctor2.set_location(
        latitude=36.8189,
        longitude=10.1658,
        address='Rue de la Liberté, Tunis 1002',
        clinic_name='Children\'s Health Center'
    )
    doctor2.rating = 4.8
    doctor2.total_reviews = 45
    db.save_user(doctor2)
    
    # Add timeslots for doctor2
    slots = [
        TimeSlot(None, doctor2.id, '2024-12-15', '08:00', '09:00'),
        TimeSlot(None, doctor2.id, '2024-12-15', '11:00', '12:00'),
        TimeSlot(None, doctor2.id, '2024-12-16', '08:00', '09:00'),
    ]
    for slot in slots:
        db.save_timeslot(slot)
        doctor2.add_timeslot(slot)
    
    # Doctor 3 - Dentist
    doctor3 = Doctor(
        id=None,
        email='dr.karim@dental.com',
        password=auth.hash_password('password123'),
        name='Dr. Karim Trabelsi',
        specialty='Dentistry'
    )
    doctor3.set_location(
        latitude=36.8000,
        longitude=10.1900,
        address='Avenue de France, Tunis 1001',
        clinic_name='Smile Dental Clinic'
    )
    doctor3.rating = 4.3
    doctor3.total_reviews = 19
    db.save_user(doctor3)
    
    # Add timeslots for doctor3
    slots = [
        TimeSlot(None, doctor3.id, '2024-12-15', '10:00', '11:00'),
        TimeSlot(None, doctor3.id, '2024-12-15', '15:00', '16:00'),
        TimeSlot(None, doctor3.id, '2024-12-16', '10:00', '11:00'),
    ]
    for slot in slots:
        db.save_timeslot(slot)
        doctor3.add_timeslot(slot)
    
    # Doctor 4 - General Practitioner
    doctor4 = Doctor(
        id=None,
        email='dr.leila@clinic.com',
        password=auth.hash_password('password123'),
        name='Dr. Leila Bouaziz',
        specialty='General Practice'
    )
    doctor4.set_location(
        latitude=36.8120,
        longitude=10.1750,
        address='Avenue Mohamed V, Tunis 1002',
        clinic_name='Family Health Clinic'
    )
    doctor4.rating = 4.6
    doctor4.total_reviews = 52
    db.save_user(doctor4)
    
    # Add timeslots for doctor4
    slots = [
        TimeSlot(None, doctor4.id, '2024-12-15', '09:00', '10:00'),
        TimeSlot(None, doctor4.id, '2024-12-15', '13:00', '14:00'),
        TimeSlot(None, doctor4.id, '2024-12-16', '09:00', '10:00'),
        TimeSlot(None, doctor4.id, '2024-12-16', '11:00', '12:00'),
    ]
    for slot in slots:
        db.save_timeslot(slot)
        doctor4.add_timeslot(slot)
    
    stats = db.get_stats()
    print(f"✅ Added {stats['total_doctors']} doctors with locations")
    print(f"✅ Added {stats['total_timeslots']} time slots")


def seed_patients():
    """Add sample patients"""
    
    patient1 = Patient(
        id=None,
        email='patient1@email.com',
        password=auth.hash_password('password123'),
        name='Ali Bouazizi'
    )
    patient1.date_of_birth = '1990-05-15'
    patient1.address = 'Tunis, Tunisia'
    db.save_user(patient1)
    
    patient2 = Patient(
        id=None,
        email='patient2@email.com',
        password=auth.hash_password('password123'),
        name='Sara Trabelsi'
    )
    patient2.date_of_birth = '1985-08-22'
    patient2.address = 'Ariana, Tunisia'
    db.save_user(patient2)
    
    stats = db.get_stats()
    print(f"✅ Added {stats['total_patients']} patients")


def seed_admins():
    """Add default admin"""
    admin = User(
        id=None,
        email='admin@medibook.com',
        password=auth.hash_password('password123'),
        name='System Administrator',
        role='admin'
    )
    db.save_user(admin)
    print("✅ Added default admin")


def main():
    """Run seeding"""
    print("\n🌱 Seeding database with sample data...\n")
    
    # Reset database first
    db.reset_database()
    
    # Add data
    seed_doctors()
    seed_patients()
    seed_admins()
    
    # Show stats
    print("\n📊 Database Statistics:")
    stats = db.get_stats()
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    print("\n✅ Seeding completed successfully!")
    print("\n🔑 Test Credentials:")
    print("   Admin:")
    print("     - admin@medibook.com / password123")
    print("   Doctors:")
    print("     - dr.ahmed@clinic.com / password123")
    print("     - dr.fatima@hospital.com / password123")
    print("     - dr.karim@dental.com / password123")
    print("     - dr.leila@clinic.com / password123")
    print("   Patients:")
    print("     - patient1@email.com / password123")
    print("     - patient2@email.com / password123")
    print()


if __name__ == '__main__':
    main()
