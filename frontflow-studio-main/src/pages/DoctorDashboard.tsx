import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Header } from "@/components/layout/Header";
import { Footer } from "@/components/layout/Footer";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Calendar, Clock, User, FileText, CheckCircle, XCircle } from "lucide-react";
import { toast } from "sonner";
import { addDoctorAvailability, deleteAvailability, getDoctorAvailability } from "@/lib/api";

interface Appointment {
  id: number;
  patient_id: number;
  patient_name?: string;
  patient_email?: string;
  doctor_id: number;
  doctor_name?: string;
  timeslot_id: number;
  date: string;
  start_time: string;
  end_time: string;
  notes?: string;
  status: "pending" | "confirmed" | "completed" | "cancelled";
}

interface TimeSlot {
  id: number;
  doctor_id: number;
  date: string;
  start_time: string;
  end_time: string;
  is_available: boolean;
}

interface User {
  id: number;
  email: string;
  name: string;
  role: "patient" | "doctor";
  specialty?: string;
}

export default function DoctorDashboard() {
  const navigate = useNavigate();
  const [user, setUser] = useState<User | null>(null);
  const [appointments, setAppointments] = useState<Appointment[]>([]);
  const [availability, setAvailability] = useState<TimeSlot[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<"all" | "pending" | "confirmed" | "completed" | "availability">("all");

  useEffect(() => {
    // Check if user is a doctor
    const storedUser = localStorage.getItem("user");
    if (!storedUser) {
      navigate("/");
      return;
    }

    try {
      const userData = JSON.parse(storedUser) as User;
      if (userData.role !== "doctor") {
        // Not a doctor, redirect to appropriate page
        navigate(userData.role === "patient" ? "/appointments" : "/");
        return;
      }
      setUser(userData);
      fetchAppointments(userData.id);
    } catch (e) {
      console.error("Failed to parse user");
      navigate("/");
    }
  }, [navigate]);

  const fetchAppointments = async (doctorId: number) => {
    try {
      setLoading(true);
      const strId = doctorId.toString();
      const response = await fetch(
        `/api/doctors/${doctorId}/appointments`,
        {
          headers: {
            "Content-Type": "application/json",
          },
        }
      );

      if (!response.ok) {
        throw new Error("Failed to fetch appointments");
      }

      const data = await response.json();
      // Backend returns array directly, not wrapped in object
      setAppointments(Array.isArray(data) ? data : []);

      // Also fetch availability
      const slots = await getDoctorAvailability(doctorId);
      setAvailability(slots);
    } catch (error) {
      console.error("Error fetching data:", error);
      toast.error("Failed to load dashboard data");
    } finally {
      setLoading(false);
    }
  };

  const handleAddAvailability = async (data: { date: string; start_time: string; end_time: string }) => {
    if (!user) return;
    try {
      await addDoctorAvailability(user.id, data);
      toast.success("Availability added successfully");
      // Refresh
      const slots = await getDoctorAvailability(user.id);
      setAvailability(slots);
    } catch (error) {
      console.error("Error adding availability:", error);
      toast.error("Failed to add availability");
    }
  };

  const handleDeleteAvailability = async (id: number) => {
    if (!user) return;
    try {
      if (!confirm("Are you sure you want to remove this slot?")) return;
      await deleteAvailability(id);
      toast.success("Availability removed");
      // Refresh
      const slots = await getDoctorAvailability(user.id);
      setAvailability(slots);
    } catch (error) {
      console.error("Error removing availability:", error);
      toast.error("Failed to remove availability");
    }
  };

  const handleConfirmAppointment = async (appointmentId: number) => {
    try {
      const response = await fetch(
        `/api/appointments/${appointmentId}/confirm`,
        {
          method: "PUT",
          headers: {
            "Content-Type": "application/json",
          },
        }
      );

      if (!response.ok) {
        throw new Error("Failed to confirm appointment");
      }

      toast.success("Appointment confirmed successfully");
      // Refresh appointments
      if (user) {
        await fetchAppointments(user.id);
      }
    } catch (error) {
      console.error("Error confirming appointment:", error);
      toast.error("Failed to confirm appointment");
    }
  };

  const handleCompleteAppointment = async (appointmentId: number) => {
    try {
      const response = await fetch(
        `/api/appointments/${appointmentId}/complete`,
        {
          method: "PUT",
          headers: {
            "Content-Type": "application/json",
          },
        }
      );

      if (!response.ok) {
        throw new Error("Failed to complete appointment");
      }

      toast.success("Appointment marked as completed");
      // Refresh appointments
      if (user) {
        await fetchAppointments(user.id);
      }
    } catch (error) {
      console.error("Error completing appointment:", error);
      toast.error("Failed to complete appointment");
    }
  };

  const handleCancelAppointment = async (appointmentId: number) => {
    try {
      const response = await fetch(
        `/api/appointments/${appointmentId}`,
        {
          method: "DELETE",
          headers: {
            "Content-Type": "application/json",
          },
        }
      );

      if (!response.ok) {
        throw new Error("Failed to cancel appointment");
      }

      toast.success("Appointment cancelled");
      // Refresh appointments
      if (user) {
        await fetchAppointments(user.id);
      }
    } catch (error) {
      console.error("Error cancelling appointment:", error);
      toast.error("Failed to cancel appointment");
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case "confirmed":
        return "bg-green-100 text-green-800";
      case "pending":
        return "bg-yellow-100 text-yellow-800";
      case "completed":
        return "bg-blue-100 text-blue-800";
      case "cancelled":
        return "bg-red-100 text-red-800";
      default:
        return "bg-gray-100 text-gray-800";
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case "confirmed":
        return <CheckCircle className="w-4 h-4" />;
      case "cancelled":
        return <XCircle className="w-4 h-4" />;
      default:
        return null;
    }
  };

  const filteredAppointments =
    filter === "all"
      ? appointments
      : appointments.filter((apt) => apt.status === filter);

  const stats = {
    total: appointments.length,
    pending: appointments.filter((apt) => apt.status === "pending").length,
    confirmed: appointments.filter((apt) => apt.status === "confirmed").length,
    completed: appointments.filter((apt) => apt.status === "completed").length,
  };

  if (!user) {
    return null;
  }

  return (
    <div className="min-h-screen bg-background flex flex-col">
      <Header />

      <main className="flex-grow container mx-auto px-4 py-8 mt-16">
        {/* Welcome Section */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-foreground mb-2">
            Welcome, {user.name}
          </h1>
          <p className="text-muted-foreground text-lg">
            {user.specialty} • Managing your appointments
          </p>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
          <Card>
            <CardContent className="pt-6">
              <div className="text-center">
                <div className="text-3xl font-bold text-primary mb-1">
                  {stats.total}
                </div>
                <div className="text-sm text-muted-foreground">
                  Total Appointments
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="pt-6">
              <div className="text-center">
                <div className="text-3xl font-bold text-yellow-600 mb-1">
                  {stats.pending}
                </div>
                <div className="text-sm text-muted-foreground">
                  Pending Requests
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="pt-6">
              <div className="text-center">
                <div className="text-3xl font-bold text-green-600 mb-1">
                  {stats.confirmed}
                </div>
                <div className="text-sm text-muted-foreground">
                  Confirmed
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="pt-6">
              <div className="text-center">
                <div className="text-3xl font-bold text-blue-600 mb-1">
                  {stats.completed}
                </div>
                <div className="text-sm text-muted-foreground">
                  Completed
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Filter Buttons */}
        <div className="flex gap-2 mb-6 flex-wrap">
          <Button
            variant={filter === "all" ? "default" : "outline"}
            onClick={() => setFilter("all")}
            size="sm"
          >
            All ({stats.total})
          </Button>
          <Button
            variant={filter === "pending" ? "default" : "outline"}
            onClick={() => setFilter("pending")}
            size="sm"
            className={filter === "pending" ? "bg-yellow-600 hover:bg-yellow-700" : ""}
          >
            Pending ({stats.pending})
          </Button>
          <Button
            variant={filter === "confirmed" ? "default" : "outline"}
            onClick={() => setFilter("confirmed")}
            size="sm"
            className={filter === "confirmed" ? "bg-green-600 hover:bg-green-700" : ""}
          >
            Confirmed ({stats.confirmed})
          </Button>
          <Button
            variant={filter === "completed" ? "default" : "outline"}
            onClick={() => setFilter("completed")}
            size="sm"
            className={filter === "completed" ? "bg-blue-600 hover:bg-blue-700" : ""}
          >
            Completed ({stats.completed})
          </Button>
          <Button
            variant={filter === "availability" ? "default" : "outline"}
            onClick={() => setFilter("availability")}
            size="sm"
            className={filter === "availability" ? "bg-purple-600 hover:bg-purple-700" : ""}
          >
            Availability
          </Button>
        </div>

        {/* Content Area */}
        <div className="space-y-4">
          {filter === "availability" ? (
            <div className="space-y-6">
              <Card>
                <CardHeader>
                  <CardTitle>Add Availability</CardTitle>
                </CardHeader>
                <CardContent>
                  <form
                    onSubmit={(e) => {
                      e.preventDefault();
                      const formData = new FormData(e.currentTarget);
                      handleAddAvailability({
                        date: formData.get("date") as string,
                        start_time: formData.get("start_time") as string,
                        end_time: formData.get("end_time") as string,
                      });
                      e.currentTarget.reset();
                    }}
                    className="flex gap-4 items-end flex-wrap"
                  >
                    <div className="grid w-full max-w-sm items-center gap-1.5">
                      <label htmlFor="date" className="text-sm font-medium">Date</label>
                      <input
                        type="date"
                        id="date"
                        name="date"
                        required
                        className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background file:border-0 file:bg-transparent file:text-sm file:font-medium placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
                      />
                    </div>
                    <div className="grid w-full max-w-sm items-center gap-1.5">
                      <label htmlFor="start_time" className="text-sm font-medium">Start Time</label>
                      <input
                        type="time"
                        id="start_time"
                        name="start_time"
                        required
                        className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background file:border-0 file:bg-transparent file:text-sm file:font-medium placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
                      />
                    </div>
                    <div className="grid w-full max-w-sm items-center gap-1.5">
                      <label htmlFor="end_time" className="text-sm font-medium">End Time</label>
                      <input
                        type="time"
                        id="end_time"
                        name="end_time"
                        required
                        className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background file:border-0 file:bg-transparent file:text-sm file:font-medium placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
                      />
                    </div>
                    <Button type="submit">Add Slot</Button>
                  </form>
                </CardContent>
              </Card>

              <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
                {availability.map((slot) => (
                  <Card key={slot.id}>
                    <CardContent className="pt-6">
                      <div className="flex justify-between items-start">
                        <div>
                          <div className="font-semibold">{slot.date}</div>
                          <div className="text-sm text-muted-foreground">
                            {slot.start_time} - {slot.end_time}
                          </div>
                          <Badge variant={slot.is_available ? "outline" : "secondary"} className="mt-2">
                            {slot.is_available ? "Available" : "Booked"}
                          </Badge>
                        </div>
                        {slot.is_available && (
                          <Button
                            variant="ghost"
                            size="sm"
                            onClick={() => handleDeleteAvailability(slot.id)}
                            className="text-red-500 hover:text-red-700"
                          >
                            <XCircle className="w-4 h-4" />
                          </Button>
                        )}
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </div>
          ) : (
            // Appointments List
            loading ? (
              <div className="text-center py-12">
                <p className="text-muted-foreground">Loading appointments...</p>
              </div>
            ) : filteredAppointments.length === 0 ? (
              <Card>
                <CardContent className="pt-6 text-center">
                  <Calendar className="w-12 h-12 text-muted-foreground mx-auto mb-4 opacity-50" />
                  <p className="text-muted-foreground">
                    {filter === "all"
                      ? "No appointments yet"
                      : `No ${filter} appointments`}
                  </p>
                </CardContent>
              </Card>
            ) : (
              filteredAppointments.map((appointment) => (
                <Card key={appointment.id} className="hover:shadow-md transition-shadow">
                  <CardContent className="pt-6">
                    <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
                      {/* Left Side - Appointment Info */}
                      <div className="flex-1">
                        <div className="flex items-start gap-4">
                          <div className="w-12 h-12 rounded-full bg-primary/10 flex items-center justify-center flex-shrink-0">
                            <User className="w-6 h-6 text-primary" />
                          </div>
                          <div className="flex-1">
                            <h3 className="font-semibold text-foreground mb-1">
                              {appointment.patient_name || `Patient #${appointment.patient_id}`}
                            </h3>
                            <div className="space-y-1 text-sm text-muted-foreground">
                              <div className="flex items-center gap-2">
                                <Calendar className="w-4 h-4" />
                                {new Date(appointment.date).toLocaleDateString(
                                  "en-US",
                                  {
                                    weekday: "short",
                                    year: "numeric",
                                    month: "short",
                                    day: "numeric",
                                  }
                                )}
                              </div>
                              <div className="flex items-center gap-2">
                                <Clock className="w-4 h-4" />
                                {appointment.start_time} - {appointment.end_time}
                              </div>
                              {appointment.notes && (
                                <div className="flex items-start gap-2 mt-2">
                                  <FileText className="w-4 h-4 mt-0.5 flex-shrink-0" />
                                  <span className="text-xs italic">
                                    {appointment.notes}
                                  </span>
                                </div>
                              )}
                            </div>
                          </div>
                        </div>
                      </div>

                      {/* Right Side - Status and Actions */}
                      <div className="flex flex-col items-end gap-3">
                        <Badge className={getStatusColor(appointment.status)}>
                          <span className="flex items-center gap-1">
                            {getStatusIcon(appointment.status)}
                            {appointment.status.charAt(0).toUpperCase() +
                              appointment.status.slice(1)}
                          </span>
                        </Badge>

                        {/* Action Buttons */}
                        <div className="flex gap-2">
                          {appointment.status === "pending" && (
                            <Button
                              variant="default"
                              size="sm"
                              onClick={() =>
                                handleConfirmAppointment(appointment.id)
                              }
                              className="bg-green-600 hover:bg-green-700"
                            >
                              Confirm
                            </Button>
                          )}
                          {appointment.status === "confirmed" && (
                            <Button
                              variant="default"
                              size="sm"
                              onClick={() =>
                                handleCompleteAppointment(appointment.id)
                              }
                              className="bg-blue-600 hover:bg-blue-700"
                            >
                              Complete
                            </Button>
                          )}
                          {(appointment.status === "pending" ||
                            appointment.status === "confirmed") && (
                              <Button
                                variant="outline"
                                size="sm"
                                onClick={() => handleCancelAppointment(appointment.id)}
                                className="text-red-600 hover:text-red-700 hover:border-red-600"
                              >
                                Cancel
                              </Button>
                            )}
                        </div>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))
            )
          )}
        </div>
      </main>

      <Footer />
    </div>
  );
}
