import { useParams, useNavigate } from "react-router-dom";
import { useEffect, useState } from "react";
import { Header } from "@/components/layout/Header";
import { Footer } from "@/components/layout/Footer";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Star, MapPin, Phone, ArrowLeft } from "lucide-react";
import { getDoctor, getDoctorTimeSlots, bookAppointment } from "@/lib/api";
import type { Doctor, TimeSlot } from "@/lib/api";
import { toast } from "sonner";

const DoctorDetail = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [doctor, setDoctor] = useState<Doctor | null>(null);
  const [timeSlots, setTimeSlots] = useState<TimeSlot[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [selectedSlot, setSelectedSlot] = useState<TimeSlot | null>(null);
  const [notes, setNotes] = useState("");
  const [isBooking, setIsBooking] = useState(false);

  useEffect(() => {
    const fetchDoctor = async () => {
      if (!id) return;
      try {
        setIsLoading(true);
        const doctorData = await getDoctor(parseInt(id));
        setDoctor(doctorData);

        const slots = await getDoctorTimeSlots(parseInt(id));
        setTimeSlots(slots);
      } catch (error) {
        console.error("Failed to fetch doctor:", error);
        toast.error("Failed to load doctor details");
      } finally {
        setIsLoading(false);
      }
    };

    fetchDoctor();
  }, [id]);

  const handleBookAppointment = async () => {
    const userStr = localStorage.getItem("user");
    if (!userStr) {
      toast.error("Please login to book an appointment");
      navigate("/");
      return;
    }

    try {
      const user = JSON.parse(userStr);
      if (user.role !== "patient") {
        toast.error("Only patients can book appointments");
        return;
      }

      if (!selectedSlot || !doctor) {
        toast.error("Please select a time slot");
        return;
      }

      setIsBooking(true);
      const appointment = await bookAppointment({
        patient_id: user.id,
        doctor_id: doctor.id,
        timeslot_id: selectedSlot.id,
        notes: notes || undefined,
      });

      toast.success("Appointment booked successfully!");
      setSelectedSlot(null);
      setNotes("");

      // Refresh timeslots
      const slots = await getDoctorTimeSlots(doctor.id);
      setTimeSlots(slots);
    } catch (error) {
      toast.error(error instanceof Error ? error.message : "Failed to book appointment");
    } finally {
      setIsBooking(false);
    }
  };

  if (isLoading) {
    return (
      <div className="min-h-screen flex flex-col">
        <Header />
        <main className="flex-1 container mx-auto px-4 py-8">
          <div className="flex items-center justify-center py-16">
            <p className="text-muted-foreground">Loading doctor details...</p>
          </div>
        </main>
        <Footer />
      </div>
    );
  }

  if (!doctor) {
    return (
      <div className="min-h-screen flex flex-col">
        <Header />
        <main className="flex-1 container mx-auto px-4 py-8">
          <div className="text-center py-16">
            <p className="text-lg text-muted-foreground mb-4">Doctor not found</p>
            <Button onClick={() => navigate("/doctors")}>Back to Doctors</Button>
          </div>
        </main>
        <Footer />
      </div>
    );
  }

  const initials = doctor.name
    .split(" ")
    .map((n) => n[0])
    .join("")
    .slice(0, 2)
    .toUpperCase();

  const availableSlots = timeSlots.filter((slot) => slot.is_available);

  return (
    <div className="min-h-screen flex flex-col">
      <Header />
      <main className="flex-1 container mx-auto px-4 py-8">
        {/* Back Button */}
        <Button
          variant="ghost"
          onClick={() => navigate("/doctors")}
          className="mb-6"
        >
          <ArrowLeft className="w-4 h-4 mr-2" />
          Back to Doctors
        </Button>

        <div className="grid md:grid-cols-3 gap-8">
          {/* Doctor Info */}
          <div className="md:col-span-1">
            <Card>
              <CardContent className="pt-6">
                <div className="text-center mb-6">
                  <div className="w-24 h-24 rounded-2xl gradient-hero flex items-center justify-center text-primary-foreground text-2xl font-semibold mx-auto mb-4">
                    {initials}
                  </div>
                  <h1 className="text-2xl font-bold mb-2">{doctor.name}</h1>
                  <Badge className="mb-4">{doctor.specialty}</Badge>

                  <div className="flex items-center justify-center gap-2 mb-4">
                    <Star className="w-5 h-5 fill-primary text-primary" />
                    <span className="font-semibold">{doctor.rating.toFixed(1)}</span>
                    <span className="text-muted-foreground">
                      ({doctor.total_reviews} reviews)
                    </span>
                  </div>
                </div>

                <div className="space-y-4 border-t pt-4">
                  {doctor.clinic_name && (
                    <div>
                      <p className="text-sm text-muted-foreground mb-1">Clinic</p>
                      <p className="font-medium">{doctor.clinic_name}</p>
                    </div>
                  )}

                  {doctor.address && (
                    <div>
                      <div className="flex gap-2 items-start">
                        <MapPin className="w-4 h-4 mt-1 flex-shrink-0 text-primary" />
                        <div>
                          <p className="text-sm text-muted-foreground mb-1">Address</p>
                          <p className="font-medium">{doctor.address}</p>
                        </div>
                      </div>
                    </div>
                  )}

                  {doctor.email && (
                    <div>
                      <p className="text-sm text-muted-foreground mb-1">Email</p>
                      <p className="font-medium text-sm break-all">{doctor.email}</p>
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Booking Section */}
          <div className="md:col-span-2">
            <Card>
              <CardHeader>
                <CardTitle>Book an Appointment</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-6">
                  {/* Available Slots */}
                  <div>
                    <h3 className="font-semibold mb-4">Available Time Slots</h3>
                    {availableSlots.length > 0 ? (
                      <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
                        {availableSlots.map((slot) => (
                          <button
                            key={slot.id}
                            onClick={() => setSelectedSlot(slot)}
                            className={`p-4 rounded-lg border-2 transition-all ${
                              selectedSlot?.id === slot.id
                                ? "border-primary bg-primary/10"
                                : "border-border hover:border-primary/50"
                            }`}
                          >
                            <div className="text-sm font-medium">{slot.date}</div>
                            <div className="text-xs text-muted-foreground mt-1">
                              {slot.start_time} - {slot.end_time}
                            </div>
                          </button>
                        ))}
                      </div>
                    ) : (
                      <p className="text-muted-foreground">
                        No available time slots at the moment
                      </p>
                    )}
                  </div>

                  {/* Notes */}
                  <div>
                    <label className="text-sm font-medium mb-2 block">
                      Additional Notes (Optional)
                    </label>
                    <textarea
                      value={notes}
                      onChange={(e) => setNotes(e.target.value)}
                      placeholder="Describe your symptoms or reason for the appointment..."
                      className="w-full px-4 py-2 rounded-lg border border-border bg-background focus:outline-none focus:border-primary resize-none"
                      rows={4}
                    />
                  </div>

                  {/* Book Button */}
                  <Button
                    onClick={handleBookAppointment}
                    disabled={!selectedSlot || isBooking}
                    className="w-full"
                    size="lg"
                  >
                    {isBooking ? "Booking..." : "Confirm Booking"}
                  </Button>

                  {selectedSlot && (
                    <Card className="bg-muted">
                      <CardContent className="pt-6">
                        <p className="text-sm text-muted-foreground mb-2">
                          Selected Appointment:
                        </p>
                        <p className="font-medium">
                          {selectedSlot.date} from {selectedSlot.start_time} to{" "}
                          {selectedSlot.end_time}
                        </p>
                      </CardContent>
                    </Card>
                  )}
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </main>
      <Footer />
    </div>
  );
};

export default DoctorDetail;
