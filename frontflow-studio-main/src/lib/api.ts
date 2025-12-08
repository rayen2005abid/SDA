/**
 * API Client for Medical Appointment System
 * Connects to Flask backend
 */

const API_BASE_URL = '/api';

// Types based on backend models
export interface User {
  id: number;
  email: string;
  name: string;
  role: 'patient' | 'doctor';
}

export interface Doctor extends User {
  specialty: string;
  rating: number;
  total_reviews: number;
  latitude?: number;
  longitude?: number;
  address?: string;
  clinic_name?: string;
}

export interface Patient extends User {
  appointments: number[];
}

export interface TimeSlot {
  id: number;
  doctor_id: number;
  date: string;
  start_time: string;
  end_time: string;
  is_available: boolean;
}

export interface Appointment {
  id: number;
  patient_id: number;
  doctor_id: number;
  timeslot_id: number;
  status: 'pending' | 'confirmed' | 'cancelled' | 'completed';
  notes?: string;
  created_at: string;
  // Additional fields returned by backend enrichment
  doctor_name?: string;
  doctor_specialty?: string;
  date?: string;
  start_time?: string;
  end_time?: string;
  is_reviewed?: boolean;
}

export interface Review {
  id: number;
  patient_id: number;
  doctor_id: number;
  rating: number;
  comment: string;
  created_at: string;
}

export interface Notification {
  id: number;
  user_id: number;
  type: 'booking' | 'cancellation' | 'confirmation' | 'completion';
  message: string;
  appointment_id?: number;
  read: boolean;
  created_at?: string;
}

// API Functions
async function fetchApi<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    headers: {
      'Content-Type': 'application/json',
    },
    ...options,
  });

  const text = await response.text();
  let data: any;

  try {
    data = text ? JSON.parse(text) : {};
  } catch (err) {
    console.error('Failed to parse JSON response:', text);
    throw new Error(`Server returned non-JSON response: ${response.status} ${response.statusText}`);
  }

  if (!response.ok) {
    throw new Error(data.error || `API Error: ${response.status} ${response.statusText}`);
  }

  return data as T;
}

// Auth
export const registerPatient = (data: { email: string; password: string; name: string }) =>
  fetchApi<{ message: string; user: Patient }>('/register/patient', {
    method: 'POST',
    body: JSON.stringify(data),
  });

export const registerDoctor = (data: {
  email: string;
  password: string;
  name: string;
  specialty: string;
  latitude?: number;
  longitude?: number;
  address?: string;
  clinic_name?: string;
}) =>
  fetchApi<{ message: string; user: Doctor }>('/register/doctor', {
    method: 'POST',
    body: JSON.stringify(data),
  });

export const login = (data: { email: string; password: string }) =>
  fetchApi<{ message: string; user: User }>('/login', {
    method: 'POST',
    body: JSON.stringify(data),
  });

// Doctors
export const getDoctors = () =>
  fetchApi<Doctor[]>('/patients/doctors');

export const getDoctor = (id: number) =>
  fetchApi<Doctor>(`/patients/doctors/${id}`);

export const getDoctorsWithLocation = () =>
  fetchApi<Doctor[]>('/patients/doctors/map');

// TimeSlots
export const getDoctorTimeSlots = (doctorId: number) =>
  fetchApi<TimeSlot[]>(`/patients/doctors/${doctorId}/slots`);

export const getDoctorAvailability = (doctorId: number) =>
  fetchApi<TimeSlot[]>(`/doctors/${doctorId}/availability`);

export const addDoctorAvailability = (doctorId: number, data: { date: string; start_time: string; end_time: string }) =>
  fetchApi<{ message: string; timeslot: TimeSlot }>(`/doctors/${doctorId}/availability`, {
    method: 'POST',
    body: JSON.stringify(data),
  });

export const deleteAvailability = (slotId: number) =>
  fetchApi<{ message: string }>(`/doctors/availability/${slotId}`, {
    method: 'DELETE',
  });

// Appointments
export const bookAppointment = (data: {
  patient_id: number;
  doctor_id: number;
  timeslot_id: number;
  notes?: string;
}) =>
  fetchApi<Appointment>('/patients/appointments', {
    method: 'POST',
    body: JSON.stringify(data),
  });

export const getPatientAppointments = (patientId: number) =>
  fetchApi<Appointment[]>(`/patients/${patientId}/appointments`);

export const getDoctorAppointments = (doctorId: number) =>
  fetchApi<Appointment[]>(`/doctors/${doctorId}/appointments`);

export const cancelAppointment = (appointmentId: number) =>
  fetchApi<{ message: string }>(`/appointments/${appointmentId}`, {
    method: 'DELETE',
  });

// Reviews
export const submitReview = (data: {
  patient_id: number;
  doctor_id: number;
  appointment_id: number;
  rating: number;
  comment: string;
}) =>
  fetchApi<Review>('/patients/reviews', {
    method: 'POST',
    body: JSON.stringify(data),
  });

export const getDoctorReviews = (doctorId: number) =>
  fetchApi<{ reviews: Review[]; average_rating: number; total_reviews: number }>(
    `/patients/doctors/${doctorId}/reviews`
  );

// Notifications
export const getNotifications = (userId: number) =>
  fetchApi<Notification[]>(`/notifications/${userId}`);

export const getUnreadNotifications = (userId: number) =>
  fetchApi<Notification[]>(`/notifications/${userId}/unread`);

export const markNotificationAsRead = (notificationId: number) =>
  fetchApi<{ message: string; notification: Notification }>(
    `/notifications/${notificationId}/read`,
    { method: 'PUT' }
  );

// Specialties list
export const SPECIALTIES = [
  'Cardiology',
  'Pediatrics',
  'Dentistry',
  'Dermatology',
  'Neurology',
  'Orthopedics',
  'Ophthalmology',
  'Psychiatry',
  'General Medicine',
];

// Admin types
export interface AdminStats {
  total_users: number;
  total_doctors: number;
  total_patients: number;
  total_timeslots: number;
  total_appointments: number;
  total_reviews: number;
}

export interface AdminUser {
  id: number;
  email: string;
  name: string;
  role: 'patient' | 'doctor' | 'admin';
}

// Admin API
export const getAdminStats = () => fetchApi<AdminStats>('/admin/stats');

export const getAllUsers = () => fetchApi<AdminUser[]>('/admin/users');

export const deleteUser = (userId: number) =>
  fetchApi<{ message: string }>(`/admin/users/${userId}`, { method: 'DELETE' });

export const getAllAppointments = () => fetchApi<Appointment[]>('/admin/appointments');

export async function deleteAppointmentAdmin(id: number): Promise<void> {
  return fetchApi<void>(`/admin/appointments/${id}`, {
    method: 'DELETE',
  });
}

// Admin Review Management
export async function getAllReviews(): Promise<Review[]> {
  return fetchApi<Review[]>('/admin/reviews');
}

export async function deleteReviewAdmin(id: number): Promise<void> {
  return fetchApi<void>(`/admin/reviews/${id}`, {
    method: 'DELETE',
  });
}

// Admin User Management
export async function updateUserAdmin(id: number, data: { name: string; email: string }): Promise<User> {
  const response = await fetchApi<{ message: string; user: User }>(`/admin/users/${id}`, {
    method: 'PUT',
    body: JSON.stringify(data),
  });
  return response.user;
}
export const loginAdmin = (data: { email: string; password: string }) =>
  fetchApi<{ message: string; user: AdminUser }>('/admin/login', {
    method: 'POST',
    body: JSON.stringify(data),
  });
