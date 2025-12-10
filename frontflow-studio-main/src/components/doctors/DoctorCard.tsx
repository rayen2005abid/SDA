import { Link } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Star, MapPin, Calendar } from "lucide-react";
import type { Doctor } from "@/lib/api";

interface DoctorCardProps {
  doctor: Doctor;
}

export function DoctorCard({ doctor }: DoctorCardProps) {
  // Generate initials for avatar
  const initials = doctor.name
    .split(" ")
    .map((n) => n[0])
    .join("")
    .slice(0, 2)
    .toUpperCase();

  return (
    <div className="group p-6 rounded-2xl bg-card border border-border hover:border-primary/30 hover:shadow-card transition-all duration-300">
      <div className="flex gap-4">
        {/* Avatar */}
        <div className="w-20 h-20 rounded-2xl gradient-hero flex items-center justify-center text-primary-foreground text-xl font-semibold flex-shrink-0">
          {initials}
        </div>

        {/* Info */}
        <div className="flex-1 min-w-0">
          <div className="flex items-start justify-between gap-2 mb-2">
            <div>
              <h3 className="font-semibold text-foreground text-lg truncate">
                {doctor.name}
              </h3>
              <Badge variant="secondary" className="mt-1">
                {doctor.specialty}
              </Badge>
            </div>
            <div className="flex items-center gap-1 text-sm">
              <Star className="w-4 h-4 fill-primary text-primary" />
              <span className="font-medium text-foreground">{doctor.rating.toFixed(1)}</span>
              <span className="text-muted-foreground">({doctor.total_reviews})</span>
            </div>
          </div>

          {doctor.clinic_name && (
            <p className="text-sm text-muted-foreground mb-1 truncate">
              {doctor.clinic_name}
            </p>
          )}

          {doctor.address && (
            <div className="flex items-center gap-1 text-sm text-muted-foreground mb-4">
              <MapPin className="w-4 h-4 flex-shrink-0" />
              <span className="truncate">{doctor.address}</span>
            </div>
          )}

          <div className="flex gap-2">
            <Button size="sm" asChild className="flex-1">
              <Link to={`/doctors/${doctor.id}`}>
                <Calendar className="w-4 h-4 mr-1" />
                Book Now
              </Link>
            </Button>
            <Button size="sm" variant="outline" asChild>
              <Link to={`/doctors/${doctor.id}`}>View Profile</Link>
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
}
