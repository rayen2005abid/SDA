import { useState, useMemo, useEffect } from "react";
import { useSearchParams } from "react-router-dom";
import { Header } from "@/components/layout/Header";
import { Footer } from "@/components/layout/Footer";
import { DoctorCard } from "@/components/doctors/DoctorCard";
import { DoctorFilters } from "@/components/doctors/DoctorFilters";
import { getDoctors } from "@/lib/api";
import type { Doctor } from "@/lib/api";
import { toast } from "sonner";

const Doctors = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const [searchQuery, setSearchQuery] = useState("");
  const [specialty, setSpecialty] = useState(
    searchParams.get("specialty") || ""
  );
  const [doctors, setDoctors] = useState<Doctor[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  // Fetch doctors from API
  useEffect(() => {
    const fetchDoctors = async () => {
      try {
        setIsLoading(true);
        const data = await getDoctors();
        setDoctors(data);
      } catch (error) {
        console.error("Failed to fetch doctors:", error);
        toast.error("Failed to load doctors list");
      } finally {
        setIsLoading(false);
      }
    };

    fetchDoctors();
  }, []);

  const filteredDoctors = useMemo(() => {
    return doctors.filter((doctor) => {
      const matchesSearch =
        !searchQuery ||
        doctor.name.toLowerCase().includes(searchQuery.toLowerCase());
      const matchesSpecialty =
        !specialty || specialty === "all" || doctor.specialty === specialty;
      return matchesSearch && matchesSpecialty;
    });
  }, [searchQuery, specialty, doctors]);

  const handleSpecialtyChange = (value: string) => {
    setSpecialty(value);
    if (value && value !== "all") {
      setSearchParams({ specialty: value });
    } else {
      setSearchParams({});
    }
  };

  const handleClear = () => {
    setSearchQuery("");
    setSpecialty("");
    setSearchParams({});
  };

  return (
    <div className="min-h-screen flex flex-col">
      <Header />
      <main className="flex-1 pt-24 pb-16">
        <div className="container mx-auto px-4">
          {/* Page Header */}
          <div className="mb-8">
            <h1 className="text-3xl md:text-4xl font-bold text-foreground mb-2">
              Find a Doctor
            </h1>
            <p className="text-muted-foreground">
              Browse our network of qualified healthcare professionals
            </p>
          </div>

          {/* Filters */}
          <div className="mb-8">
            <DoctorFilters
              searchQuery={searchQuery}
              onSearchChange={setSearchQuery}
              specialty={specialty}
              onSpecialtyChange={handleSpecialtyChange}
              onClear={handleClear}
            />
          </div>

          {/* Loading State */}
          {isLoading ? (
            <div className="flex items-center justify-center py-16">
              <div className="text-center">
                <p className="text-muted-foreground">Loading doctors...</p>
              </div>
            </div>
          ) : (
            <>
              {/* Results */}
              <div className="mb-6">
                <p className="text-sm text-muted-foreground">
                  Showing {filteredDoctors.length} doctor
                  {filteredDoctors.length !== 1 ? "s" : ""}
                  {specialty && specialty !== "all" && ` in ${specialty}`}
                </p>
              </div>

              {/* Doctors Grid */}
              {filteredDoctors.length > 0 ? (
                <div className="grid md:grid-cols-2 gap-6">
                  {filteredDoctors.map((doctor, index) => (
                    <div
                      key={doctor.id}
                      className="animate-fade-in opacity-0"
                      style={{ animationDelay: `${index * 100}ms` }}
                    >
                      <DoctorCard doctor={doctor} />
                    </div>
                  ))}
                </div>
              ) : (
                <div className="text-center py-16">
                  <p className="text-lg text-muted-foreground mb-4">
                    No doctors found matching your criteria
                  </p>
                  <button
                    onClick={handleClear}
                    className="text-primary hover:underline"
                  >
                    Clear filters
                  </button>
                </div>
              )}
            </>
          )}
        </div>
      </main>
      <Footer />
    </div>
  );
};

export default Doctors;
