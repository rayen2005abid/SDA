import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
    Select,
    SelectContent,
    SelectItem,
    SelectTrigger,
    SelectValue,
} from "@/components/ui/select";
import { SPECIALTIES, registerPatient, registerDoctor } from "@/lib/api";
import { User, Stethoscope, Mail, Lock, UserPlus, MapPin, ArrowLeft } from "lucide-react";
import { LocationPicker } from "@/components/auth/LocationPicker";
import { toast } from "sonner";
import { Header } from "@/components/layout/Header";
import { Footer } from "@/components/layout/Footer";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";

export default function Register() {
    const navigate = useNavigate();
    const [userType, setUserType] = useState<"patient" | "doctor">("doctor"); // Default to doctor as per user request context
    const [isLoading, setIsLoading] = useState(false);

    // Form states
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [name, setName] = useState("");
    const [specialty, setSpecialty] = useState("");
    const [latitude, setLatitude] = useState<number | null>(null);
    const [longitude, setLongitude] = useState<number | null>(null);

    const handleRegister = async (e: React.FormEvent) => {
        e.preventDefault();

        if (!name || !email || !password) {
            toast.error("Please fill in all required fields");
            return;
        }

        if (userType === "doctor" && !specialty) {
            toast.error("Please select a specialty");
            return;
        }

        setIsLoading(true);

        try {
            let user;
            if (userType === "patient") {
                const response = await registerPatient({ name, email, password });
                user = response.user;
            } else {
                const response = await registerDoctor({
                    name,
                    email,
                    password,
                    specialty,
                    latitude: latitude || undefined,
                    longitude: longitude || undefined
                });
                user = response.user;
            }

            toast.success("Account created successfully! Welcome to MediBook.");
            localStorage.setItem('user', JSON.stringify(user));

            // Redirect based on role
            if (user.role === 'admin') {
                navigate('/admin');
            } else if (user.role === 'doctor') {
                navigate('/dashboard');
            } else {
                navigate('/doctors');
            }

        } catch (error) {
            toast.error(error instanceof Error ? error.message : "Registration failed. Please try again.");
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="min-h-screen flex flex-col bg-gray-50">
            <Header />
            <main className="flex-1 container mx-auto px-4 py-8 mt-16 flex items-center justify-center">
                <Card className="w-full max-w-md shadow-lg">
                    <CardHeader className="space-y-1">
                        <CardTitle className="text-2xl font-bold text-center">Create an Account</CardTitle>
                        <CardDescription className="text-center">
                            Enter your details below to create your account
                        </CardDescription>
                    </CardHeader>
                    <CardContent>
                        <form onSubmit={handleRegister} className="space-y-4">
                            {/* User Type Selection */}
                            <div className="flex gap-3 p-1 bg-muted rounded-lg mb-6">
                                <button
                                    type="button"
                                    onClick={() => setUserType("patient")}
                                    className={`flex-1 flex items-center justify-center gap-2 py-2.5 rounded-md text-sm font-medium transition-all ${userType === "patient"
                                        ? "bg-background shadow-soft text-foreground"
                                        : "text-muted-foreground hover:text-foreground"
                                        }`}
                                >
                                    <User className="w-4 h-4" />
                                    Patient
                                </button>
                                <button
                                    type="button"
                                    onClick={() => setUserType("doctor")}
                                    className={`flex-1 flex items-center justify-center gap-2 py-2.5 rounded-md text-sm font-medium transition-all ${userType === "doctor"
                                        ? "bg-background shadow-soft text-foreground"
                                        : "text-muted-foreground hover:text-foreground"
                                        }`}
                                >
                                    <Stethoscope className="w-4 h-4" />
                                    Doctor
                                </button>
                            </div>

                            <div className="space-y-2">
                                <Label htmlFor="register-name">Full Name</Label>
                                <div className="relative">
                                    <UserPlus className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                                    <Input
                                        id="register-name"
                                        type="text"
                                        placeholder={userType === 'doctor' ? "Dr. John Doe" : "John Doe"}
                                        className="pl-10"
                                        value={name}
                                        onChange={(e) => setName(e.target.value)}
                                        required
                                    />
                                </div>
                            </div>

                            <div className="space-y-2">
                                <Label htmlFor="register-email">Email</Label>
                                <div className="relative">
                                    <Mail className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                                    <Input
                                        id="register-email"
                                        type="email"
                                        placeholder="you@example.com"
                                        className="pl-10"
                                        value={email}
                                        onChange={(e) => setEmail(e.target.value)}
                                        required
                                    />
                                </div>
                            </div>

                            <div className="space-y-2">
                                <Label htmlFor="register-password">Password</Label>
                                <div className="relative">
                                    <Lock className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                                    <Input
                                        id="register-password"
                                        type="password"
                                        placeholder="Min. 6 characters"
                                        className="pl-10"
                                        value={password}
                                        onChange={(e) => setPassword(e.target.value)}
                                        required
                                    />
                                </div>
                            </div>

                            {userType === "doctor" && (
                                <div className="space-y-4 animate-in fade-in slide-in-from-top-4 duration-300">
                                    <div className="space-y-2">
                                        <Label>Specialty</Label>
                                        <Select value={specialty} onValueChange={setSpecialty}>
                                            <SelectTrigger>
                                                <SelectValue placeholder="Select your specialty" />
                                            </SelectTrigger>
                                            <SelectContent>
                                                {SPECIALTIES.map((spec) => (
                                                    <SelectItem key={spec} value={spec}>
                                                        {spec}
                                                    </SelectItem>
                                                ))}
                                            </SelectContent>
                                        </Select>
                                    </div>

                                    <LocationPicker
                                        onLocationSelect={(lat, lng) => {
                                            setLatitude(lat);
                                            setLongitude(lng);
                                        }}
                                    />
                                    {latitude && longitude && (
                                        <div className="p-2 bg-muted/50 rounded text-xs text-muted-foreground flex items-center gap-2">
                                            <MapPin className="w-3 h-3" />
                                            <span className="truncate">
                                                Location selected: {latitude.toFixed(4)}, {longitude.toFixed(4)}
                                            </span>
                                        </div>
                                    )}
                                </div>
                            )}

                            <Button type="submit" className="w-full mt-4" disabled={isLoading}>
                                {isLoading ? "Creating account..." : "Create Account"}
                            </Button>

                            <div className="text-center text-sm text-muted-foreground mt-4">
                                Already have an account?{" "}
                                <Button variant="link" className="p-0 h-auto font-normal" onClick={() => navigate('/')}>
                                    Sign in on home page
                                </Button>
                            </div>
                        </form>
                    </CardContent>
                </Card>
            </main>
            <Footer />
        </div>
    );
}
