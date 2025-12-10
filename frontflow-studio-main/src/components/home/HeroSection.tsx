import { Button } from "@/components/ui/button";
import { Link } from "react-router-dom";
import { Search, Calendar, Star, Shield } from "lucide-react";

export function HeroSection() {
  return (
    <section className="relative pt-32 pb-20 md:pt-40 md:pb-32 overflow-hidden">
      {/* Background decoration */}
      <div className="absolute inset-0 -z-10">
        <div className="absolute top-20 right-0 w-96 h-96 bg-primary/5 rounded-full blur-3xl" />
        <div className="absolute bottom-0 left-0 w-80 h-80 bg-accent/30 rounded-full blur-3xl" />
      </div>

      <div className="container mx-auto px-4">
        <div className="max-w-4xl mx-auto text-center">
          {/* Badge */}
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-accent text-accent-foreground text-sm font-medium mb-8 animate-fade-in">
            <Shield className="w-4 h-4" />
            Trusted by 0+ patients + no doctor wants to be in the platform '
          </div>

          {/* Headline */}
          <h1 className="text-4xl md:text-5xl lg:text-6xl font-bold text-foreground mb-6 animate-fade-in [animation-delay:100ms] opacity-0">
            Find & Book Your{" "}
            <span className="text-primary">Perfect Doctor</span>
          </h1>

          {/* Subheadline */}
          <p className="text-lg md:text-xl text-muted-foreground max-w-2xl mx-auto mb-10 animate-fade-in [animation-delay:200ms] opacity-0">
            Connect with top-rated healthcare professionals in your area. 
            Book appointments instantly and take control of your health journey.
          </p>

          {/* CTA Buttons */}
          <div className="flex flex-col sm:flex-row items-center justify-center gap-4 mb-16 animate-fade-in [animation-delay:300ms] opacity-0">
            <Button size="lg" asChild className="text-base px-8">
              <Link to="/doctors">
                <Search className="w-5 h-5 mr-2" />
                Find a Doctor
              </Link>
            </Button>
            <Button size="lg" variant="outline" asChild className="text-base px-8">
              <Link to="/about">
                Learn More
              </Link>
            </Button>
          </div>

          {/* Stats */}
          <div className="grid grid-cols-3 gap-8 max-w-2xl mx-auto animate-fade-in [animation-delay:400ms] opacity-0">
            <div className="text-center">
              <div className="text-3xl md:text-4xl font-bold text-foreground mb-1">5+</div>
              <div className="text-sm text-muted-foreground">Verified Doctors</div>
            </div>
            <div className="text-center">
              <div className="text-3xl md:text-4xl font-bold text-foreground mb-1">50+</div>
              <div className="text-sm text-muted-foreground">Appointments</div>
            </div>
            <div className="text-center">
              <div className="text-3xl md:text-4xl font-bold text-foreground mb-1">3</div>
              <div className="text-sm text-muted-foreground flex items-center justify-center gap-1">
                <Star className="w-4 h-4 fill-primary text-primary" />
                Rating
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
