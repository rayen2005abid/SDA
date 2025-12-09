import { useEffect, useState, useMemo, useCallback } from "react";
import { Navigate } from "react-router-dom";
import { Header } from "@/components/layout/Header";
import { Footer } from "@/components/layout/Footer";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Calendar, Clock, Stethoscope, Trash2, ChevronLeft, ChevronRight } from "lucide-react";
import { getPatientAppointments, cancelAppointment } from "@/lib/api";
import type { Appointment } from "@/lib/api";
import { toast } from "sonner";
import { ReviewDialog } from "@/components/appointments/ReviewDialog";

const Appointments = () => {
  const [appointments, setAppointments] = useState<Appointment[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isCanceling, setIsCanceling] = useState<number | null>(null);
  const [reviewDialog, setReviewDialog] = useState<{ open: boolean; appointment: Appointment | null }>({
    open: false,
    appointment: null
  });
  const [view, setView] = useState<'month' | 'list'>('month');
  const [currentMonth, setCurrentMonth] = useState(new Date());

  const userStr = localStorage.getItem("user");
  const user = userStr ? JSON.parse(userStr) : null;

  if (!user || user.role !== "patient") {
    return <Navigate to="/" />;
  }

  useEffect(() => {
    const fetchAppointments = async () => {
      try {
        setIsLoading(true);
        const data = await getPatientAppointments(user.id);
        setAppointments(data);
      } catch (error) {
        console.error("Failed to fetch appointments:", error);
        toast.error("Failed to load appointments");
      } finally {
        setIsLoading(false);
      }
    };

    fetchAppointments();
  }, [user.id]);

  const refreshAppointments = useCallback(async () => {
    try {
      const data = await getPatientAppointments(user.id);
      setAppointments(data);
    } catch (error) {
      console.error("Failed to refresh appointments", error);
    }
  }, [user.id]);

  const handleCancel = async (appointmentId: number) => {
    if (!confirm("Are you sure you want to cancel this appointment?")) return;

    try {
      setIsCanceling(appointmentId);
      await cancelAppointment(appointmentId);
      toast.success("Appointment cancelled successfully");
      setAppointments(appointments.filter((apt) => apt.id !== appointmentId));
    } catch (error) {
      toast.error(error instanceof Error ? error.message : "Failed to cancel appointment");
    } finally {
      setIsCanceling(null);
    }
  };

  const upcomingAppointments = useMemo(() =>
    appointments
      .filter((apt) => apt.status === "pending" || apt.status === "confirmed")
      .sort((a, b) => new Date(a.date || "").getTime() - new Date(b.date || "").getTime()),
    [appointments]
  );

  const pastAppointments = useMemo(() =>
    appointments
      .filter((apt) => apt.status === "completed" || apt.status === "cancelled")
      .sort((a, b) => new Date(b.date || "").getTime() - new Date(a.date || "").getTime()),
    [appointments]
  );

  const appointmentsByDate = useMemo(() => {
    const map = new Map<string, Appointment[]>();
    upcomingAppointments.forEach((apt) => {
      const date = apt.date || "";
      if (!map.has(date)) map.set(date, []);
      map.get(date)!.push(apt);
    });
    return map;
  }, [upcomingAppointments]);

  const getStatusColor = (status: string) => {
    switch (status) {
      case "confirmed":
        return "bg-green-500";
      case "pending":
        return "bg-yellow-500";
      case "completed":
        return "bg-blue-500";
      case "cancelled":
        return "bg-red-500";
      default:
        return "bg-gray-500";
    }
  };

  const openReviewDialog = (appointment: Appointment) => {
    setReviewDialog({ open: true, appointment });
  };

  const getDaysInMonth = (date: Date) => {
    return new Date(date.getFullYear(), date.getMonth() + 1, 0).getDate();
  };

  const getFirstDayOfMonth = (date: Date) => {
    return new Date(date.getFullYear(), date.getMonth(), 1).getDay();
  };

  const previousMonth = () => {
    setCurrentMonth(new Date(currentMonth.getFullYear(), currentMonth.getMonth() - 1));
  };

  const nextMonth = () => {
    setCurrentMonth(new Date(currentMonth.getFullYear(), currentMonth.getMonth() + 1));
  };

  const monthDays = Array.from({ length: getDaysInMonth(currentMonth) }, (_, i) => i + 1);
  const emptyDays = Array.from({ length: getFirstDayOfMonth(currentMonth) }, (_, i) => i);
  const monthName = currentMonth.toLocaleDateString('en-US', { month: 'long', year: 'numeric' });

  if (isLoading) {
    return (
      <div className="min-h-screen flex flex-col">
        <Header />
        <main className="flex-1 container mx-auto px-4 py-8">
          <div className="flex items-center justify-center py-16">
            <p className="text-muted-foreground">Loading appointments...</p>
          </div>
        </main>
        <Footer />
      </div>
    );
  }

  return (
    <div className="min-h-screen flex flex-col">
      <Header />
      <main className="flex-1 container mx-auto px-4 py-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold mb-2">My Appointments</h1>
          <p className="text-muted-foreground">
            {appointments.length === 0
              ? "You haven't booked any appointments yet"
              : `${upcomingAppointments.length} upcoming appointment${upcomingAppointments.length !== 1 ? "s" : ""}`}
          </p>
        </div>

        {appointments.length === 0 ? (
          <Card className="border-dashed">
            <CardContent className="pt-12 pb-12 text-center">
              <Calendar className="w-16 h-16 text-muted-foreground mx-auto mb-4 opacity-30" />
              <p className="text-lg font-medium mb-2">No appointments yet</p>
              <p className="text-muted-foreground mb-6">Book your first appointment with a doctor</p>
              <Button size="lg" asChild>
                <a href="/doctors">Find a Doctor</a>
              </Button>
            </CardContent>
          </Card>
        ) : (
          <div className="grid lg:grid-cols-3 gap-8">
            {/* Calendar View */}
            <div className="lg:col-span-2">
              {/* View Toggle */}
              <div className="flex gap-2 mb-6">
                <Button
                  variant={view === 'month' ? 'default' : 'outline'}
                  onClick={() => setView('month')}
                  className="flex-1"
                >
                  <Calendar className="w-4 h-4 mr-2" />
                  Calendar
                </Button>
                <Button
                  variant={view === 'list' ? 'default' : 'outline'}
                  onClick={() => setView('list')}
                  className="flex-1"
                >
                  <Clock className="w-4 h-4 mr-2" />
                  Timeline
                </Button>
              </div>

              {view === 'month' ? (
                // Calendar Grid View
                <Card>
                  <CardHeader>
                    <div className="flex items-center justify-between">
                      <CardTitle>{monthName}</CardTitle>
                      <div className="flex gap-2">
                        <Button variant="ghost" size="icon" onClick={previousMonth}>
                          <ChevronLeft className="w-4 h-4" />
                        </Button>
                        <Button variant="ghost" size="icon" onClick={nextMonth}>
                          <ChevronRight className="w-4 h-4" />
                        </Button>
                      </div>
                    </div>
                  </CardHeader>
                  <CardContent>
                    {/* Day names */}
                    <div className="grid grid-cols-7 gap-2 mb-4">
                      {['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].map((day) => (
                        <div key={day} className="text-center text-xs font-semibold text-muted-foreground py-2">
                          {day}
                        </div>
                      ))}
                    </div>

                    {/* Calendar days */}
                    <div className="grid grid-cols-7 gap-2">
                      {emptyDays.map((_, i) => (
                        <div key={`empty-${i}`} className="aspect-square" />
                      ))}
                      {monthDays.map((day) => {
                        const dateStr = `${currentMonth.getFullYear()}-${String(currentMonth.getMonth() + 1).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
                        const dayAppointments = appointmentsByDate.get(dateStr) || [];
                        const isToday =
                          new Date().toDateString() === new Date(currentMonth.getFullYear(), currentMonth.getMonth(), day).toDateString();

                        return (
                          <button
                            key={day}
                            className={`aspect-square rounded-lg border-2 p-1 text-sm transition-all relative ${isToday
                              ? 'border-primary bg-primary/5'
                              : dayAppointments.length > 0
                                ? 'border-primary/30 bg-primary/10'
                                : 'border-border hover:border-primary/30'
                              }`}
                          >
                            <div className="font-semibold mb-1">{day}</div>
                            {dayAppointments.length > 0 && (
                              <div className="flex gap-1 flex-wrap justify-center">
                                {dayAppointments.slice(0, 2).map((apt, idx) => (
                                  <div
                                    key={idx}
                                    className={`w-2 h-2 rounded-full ${getStatusColor(apt.status)}`}
                                  />
                                ))}
                                {dayAppointments.length > 2 && (
                                  <div className="text-xs text-muted-foreground">+{dayAppointments.length - 2}</div>
                                )}
                              </div>
                            )}
                          </button>
                        );
                      })}
                    </div>
                  </CardContent>
                </Card>
              ) : (
                // Timeline List View
                <div className="space-y-3">
                  {upcomingAppointments.length === 0 ? (
                    <Card>
                      <CardContent className="pt-8 pb-8 text-center">
                        <p className="text-muted-foreground">No upcoming appointments</p>
                      </CardContent>
                    </Card>
                  ) : (
                    upcomingAppointments.map((apt) => (
                      <Card key={apt.id} className="hover:shadow-md transition-shadow overflow-hidden">
                        <CardContent className="p-0">
                          <div className="flex">
                            {/* Date indicator */}
                            <div className="bg-gradient-to-b from-primary/20 to-primary/5 border-r px-4 py-4 min-w-24 text-center">
                              <div className="text-2xl font-bold text-primary">
                                {new Date(apt.date || "").getDate()}
                              </div>
                              <div className="text-xs text-muted-foreground uppercase">
                                {new Date(apt.date || "").toLocaleDateString('en-US', { month: 'short' })}
                              </div>
                            </div>

                            {/* Details */}
                            <div className="flex-1 p-4">
                              <div className="flex items-start justify-between mb-2">
                                <div>
                                  <h3 className="font-semibold text-lg">{apt.doctor_name || "Doctor"}</h3>
                                  <p className="text-sm text-muted-foreground">{apt.doctor_specialty}</p>
                                </div>
                                <Badge className={`${getStatusColor(apt.status)} capitalize`}>
                                  {apt.status}
                                </Badge>
                              </div>
                              <div className="flex items-center gap-4 text-sm text-muted-foreground">
                                <div className="flex items-center gap-1">
                                  <Clock className="w-4 h-4" />
                                  {apt.start_time} - {apt.end_time}
                                </div>
                              </div>
                            </div>

                            {/* Cancel button */}
                            {apt.status !== "cancelled" && (
                              <div className="px-4 py-4 flex items-center">
                                <Button
                                  variant="ghost"
                                  size="sm"
                                  onClick={() => handleCancel(apt.id)}
                                  disabled={isCanceling === apt.id}
                                  className="text-red-600 hover:text-red-700 hover:bg-red-50"
                                >
                                  <Trash2 className="w-4 h-4" />
                                </Button>
                              </div>
                            )}
                          </div>
                        </CardContent>
                      </Card>
                    ))
                  )}
                </div>
              )}

            </div>

            {/* Past Appointments Section - Visible in both views */}
            {pastAppointments.length > 0 && (
              <div className="lg:col-span-2 mt-8 space-y-3">
                <h3 className="font-semibold text-lg">Past Appointments</h3>
                {pastAppointments.map((apt) => (
                  <Card key={apt.id} className="hover:shadow-md transition-shadow overflow-hidden bg-muted/30">
                    <CardContent className="p-0">
                      <div className="flex">
                        {/* Date indicator */}
                        <div className="bg-muted px-4 py-4 min-w-24 text-center border-r">
                          <div className="text-2xl font-bold text-muted-foreground">
                            {new Date(apt.date || "").getDate()}
                          </div>
                          <div className="text-xs text-muted-foreground uppercase">
                            {new Date(apt.date || "").toLocaleDateString('en-US', { month: 'short' })}
                          </div>
                        </div>

                        {/* Details */}
                        <div className="flex-1 p-4">
                          <div className="flex items-start justify-between mb-2">
                            <div>
                              <h3 className="font-semibold text-lg">{apt.doctor_name || "Doctor"}</h3>
                              <p className="text-sm text-muted-foreground">{apt.doctor_specialty}</p>
                            </div>
                            <Badge variant="outline" className="capitalize">
                              {apt.status}
                            </Badge>
                          </div>
                          <div className="flex items-center gap-4 text-sm text-muted-foreground">
                            <div className="flex items-center gap-1">
                              <Clock className="w-4 h-4" />
                              {apt.start_time} - {apt.end_time}
                            </div>
                          </div>
                        </div>

                        {/* Action button */}
                        <div className="px-4 py-4 flex items-center">
                          {apt.status === "completed" && !apt.is_reviewed && (
                            <Button
                              size="sm"
                              onClick={() => openReviewDialog(apt)}
                            >
                              Rate Doctor
                            </Button>
                          )}
                          {apt.status === "completed" && apt.is_reviewed && (
                            <Badge variant="secondary">Reviewed</Badge>
                          )}
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            )}

            {/* Sidebar - Upcoming Summary */}
            <div className="space-y-6">
              <Card>
                <CardHeader>
                  <CardTitle className="text-lg">Upcoming</CardTitle>
                </CardHeader>
                <CardContent>
                  {upcomingAppointments.length === 0 ? (
                    <p className="text-sm text-muted-foreground">No upcoming appointments</p>
                  ) : (
                    <div className="space-y-3">
                      {upcomingAppointments.slice(0, 3).map((apt) => (
                        <div key={apt.id} className="pb-3 border-b last:border-0 last:pb-0">
                          <div className="font-medium text-sm mb-1">{apt.doctor_name}</div>
                          <div className="text-xs text-muted-foreground space-y-1">
                            <div className="flex items-center gap-1">
                              <Calendar className="w-3 h-3" />
                              {apt.date}
                            </div>
                            <div className="flex items-center gap-1">
                              <Clock className="w-3 h-3" />
                              {apt.start_time}
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </CardContent>
              </Card>

              {/* Stats */}
              <div className="grid grid-cols-2 gap-3">
                <Card>
                  <CardContent className="pt-6">
                    <div className="text-2xl font-bold text-primary">{upcomingAppointments.length}</div>
                    <p className="text-xs text-muted-foreground mt-1">Upcoming</p>
                  </CardContent>
                </Card>
                <Card>
                  <CardContent className="pt-6">
                    <div className="text-2xl font-bold text-muted-foreground">{pastAppointments.length}</div>
                    <p className="text-xs text-muted-foreground mt-1">Completed</p>
                  </CardContent>
                </Card>
              </div>

              {/* Call to action */}
              {upcomingAppointments.length < 1 && (
                <Button asChild className="w-full" size="lg">
                  <a href="/doctors">Book Appointment</a>
                </Button>
              )}
            </div>
          </div>
        )
        }
      </main >
      <Footer />

      {
        reviewDialog.appointment && (
          <ReviewDialog
            open={reviewDialog.open}
            onOpenChange={(open) => setReviewDialog(prev => ({ ...prev, open }))}
            appointmentId={reviewDialog.appointment.id}
            doctorId={reviewDialog.appointment.doctor_id}
            patientId={user.id}
            onSuccess={refreshAppointments}
          />
        )
      }
    </div >
  );
};

export default Appointments;
