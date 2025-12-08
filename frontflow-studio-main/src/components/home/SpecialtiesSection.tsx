import { Link } from "react-router-dom";
import {
  Heart,
  Baby,
  Smile,
  Eye,
  Brain,
  Bone,
  Sparkles,
  Stethoscope,
} from "lucide-react";

const specialties = [
  { name: "Cardiology", icon: Heart, color: "bg-red-100 text-red-600" },
  { name: "Pediatrics", icon: Baby, color: "bg-blue-100 text-blue-600" },
  { name: "Dentistry", icon: Smile, color: "bg-cyan-100 text-cyan-600" },
  { name: "Ophthalmology", icon: Eye, color: "bg-purple-100 text-purple-600" },
  { name: "Neurology", icon: Brain, color: "bg-pink-100 text-pink-600" },
  { name: "Orthopedics", icon: Bone, color: "bg-orange-100 text-orange-600" },
  { name: "Dermatology", icon: Sparkles, color: "bg-yellow-100 text-yellow-600" },
  { name: "General Medicine", icon: Stethoscope, color: "bg-green-100 text-green-600" },
];

export function SpecialtiesSection() {
  return (
    <section className="py-20">
      <div className="container mx-auto px-4">
        <div className="text-center mb-12">
          <h2 className="text-3xl md:text-4xl font-bold text-foreground mb-4">
            Browse by Specialty
          </h2>
          <p className="text-lg text-muted-foreground">
            Find the right specialist for your health needs
          </p>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-8 gap-4">
          {specialties.map((specialty, index) => (
            <Link
              key={specialty.name}
              to={`/doctors?specialty=${specialty.name}`}
              className="group flex flex-col items-center p-4 rounded-2xl bg-card border border-border hover:border-primary/30 hover:shadow-card transition-all duration-300 animate-fade-in opacity-0"
              style={{ animationDelay: `${index * 50}ms` }}
            >
              <div
                className={`w-14 h-14 rounded-xl ${specialty.color} flex items-center justify-center mb-3 group-hover:scale-110 transition-transform`}
              >
                <specialty.icon className="w-7 h-7" />
              </div>
              <span className="text-sm font-medium text-foreground text-center">
                {specialty.name}
              </span>
            </Link>
          ))}
        </div>
      </div>
    </section>
  );
}
