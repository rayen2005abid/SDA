import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { ShieldCheck, Lock } from "lucide-react";
import { loginAdmin } from "@/lib/api";
import { toast } from "sonner";

export default function AdminLogin() {
    const navigate = useNavigate();
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [loading, setLoading] = useState(false);

    const handleLogin = async (e: React.FormEvent) => {
        e.preventDefault();
        setLoading(true);
        try {
            const response = await loginAdmin({ email, password });

            // Store user session (simplified for now)
            // In a real app we'd use context or redux
            localStorage.setItem("user", JSON.stringify(response.user));

            toast.success("Welcome back, Administrator");
            navigate("/admin");
        } catch (error: any) {
            toast.error(error.message || "Login failed");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen flex items-center justify-center bg-slate-900 px-4">
            <Card className="w-full max-w-md bg-slate-50 border-slate-200 shadow-2xl">
                <CardHeader className="space-y-1 text-center">
                    <div className="flex justify-center mb-4">
                        <div className="p-3 bg-slate-900 rounded-full">
                            <ShieldCheck className="w-8 h-8 text-white" />
                        </div>
                    </div>
                    <CardTitle className="text-2xl font-bold tracking-tight text-slate-900">
                        Admin Access
                    </CardTitle>
                    <CardDescription>
                        Enter your secure credentials to continue
                    </CardDescription>
                </CardHeader>
                <CardContent>
                    <form onSubmit={handleLogin} className="space-y-4">
                        <div className="space-y-2">
                            <Label htmlFor="email">Email</Label>
                            <Input
                                id="email"
                                type="email"
                                placeholder="admin@medibook.com"
                                value={email}
                                onChange={(e) => setEmail(e.target.value)}
                                required
                                className="border-slate-300 focus:border-slate-500"
                            />
                        </div>
                        <div className="space-y-2">
                            <Label htmlFor="password">Password</Label>
                            <div className="relative">
                                <Input
                                    id="password"
                                    type="password"
                                    placeholder="••••••••"
                                    value={password}
                                    onChange={(e) => setPassword(e.target.value)}
                                    required
                                    className="border-slate-300 focus:border-slate-500 pl-10"
                                />
                                <Lock className="w-4 h-4 absolute left-3 top-3 text-slate-400" />
                            </div>
                        </div>
                        <Button
                            type="submit"
                            className="w-full bg-slate-900 hover:bg-slate-800 text-white"
                            disabled={loading}
                        >
                            {loading ? "Authenticating..." : "Sign In"}
                        </Button>
                        <div className="text-center text-sm">
                            <span className="text-muted-foreground mr-1">Not an admin?</span>
                            <a href="/" className="text-slate-900 hover:underline font-medium">
                                Return to Home
                            </a>
                        </div>
                    </form>
                </CardContent>
            </Card>
        </div>
    );
}
