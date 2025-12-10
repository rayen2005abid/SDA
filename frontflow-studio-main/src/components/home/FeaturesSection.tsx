import { Search, Calendar, MessageSquare, MapPin } from "lucide-react";

const features = [
  {
    icon: Search,
    title: "Find Specialists",
    description:
      "Search by specialty, location, or doctor name. Filter by ratings and availability.",
  },
  {
    icon: Calendar,
    title: "Easy Booking",
    description:
      "View real-time availability and book appointments in seconds. No phone calls needed.",
  },
  {
    icon: MessageSquare,
    title: "Patient Reviews",
    description:
      "Read authentic reviews from verified patients to make informed decisions.",
  },
  {
    icon: MapPin,
    title: "Nearby Clinics",
    description:
      "Find doctors near you with our interactive map. Get directions instantly.",
  },
];

export function FeaturesSection() {
  return (
    <section className="py-20 bg-muted/50">
      <div className="container mx-auto px-4">
        <div className="text-center mb-16">
          <h2 className="text-3xl md:text-4xl font-bold text-foreground mb-4">
            Healthcare Made Simple
          </h2>
          <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
            Everything you need to manage your health appointments in one place
          </p>
        </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
          {features.map((feature, index) => (
            <div
              key={feature.title}
              className="group p-6 rounded-2xl bg-card shadow-soft hover:shadow-card transition-all duration-300 animate-fade-in opacity-0"
              style={{ animationDelay: `${index * 100}ms` }}
            >
              <div className="w-12 h-12 rounded-xl gradient-hero flex items-center justify-center mb-5 group-hover:scale-110 transition-transform">
                <feature.icon className="w-6 h-6 text-primary-foreground" />
              </div>
              <h3 className="text-lg font-semibold text-foreground mb-2">
                {feature.title}
              </h3>
              <p className="text-muted-foreground text-sm leading-relaxed">
                {feature.description}
              </p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
