import { useState, useEffect } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Menu, X, Stethoscope, LogOut } from "lucide-react";
import { AuthDialog } from "@/components/auth/AuthDialog";

interface User {
  id: number;
  email: string;
  name: string;
  role: 'patient' | 'doctor' | 'admin';
}

export function Header() {
  const navigate = useNavigate();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [authDialogOpen, setAuthDialogOpen] = useState(false);
  const [authMode, setAuthMode] = useState<"login" | "register">("login");
  const [user, setUser] = useState<User | null>(null);

  useEffect(() => {
    // Check if user is logged in
    const storedUser = localStorage.getItem('user');
    if (storedUser) {
      try {
        setUser(JSON.parse(storedUser));
      } catch (e) {
        console.error('Failed to parse user from localStorage');
      }
    }
  }, []);

  const openLogin = () => {
    setAuthMode("login");
    setAuthDialogOpen(true);
  };

  const openRegister = () => {
    setAuthMode("register");
    setAuthDialogOpen(true);
  };

  const handleAuthSuccess = () => {
    // Refresh user state and redirect based on role
    const storedUser = localStorage.getItem('user');
    if (storedUser) {
      try {
        const userData = JSON.parse(storedUser);
        setUser(userData);
        setAuthDialogOpen(false);
        // Redirect based on user role
        if (userData.role === 'admin') {
          navigate('/admin');
        } else if (userData.role === 'doctor') {
          navigate('/dashboard');
        } else {
          navigate('/doctors');
        }
      } catch (e) {
        console.error('Failed to parse user');
      }
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('user');
    setUser(null);
    navigate('/');
  };

  return (
    <>
      <header className="fixed top-0 left-0 right-0 z-50 bg-background/80 backdrop-blur-md border-b border-border">
        <div className="container mx-auto px-4">
          <div className="flex items-center justify-between h-16">
            {/* Logo */}
            <Link to="/" className="flex items-center gap-2 group">
              <div className="w-10 h-10 rounded-xl gradient-hero flex items-center justify-center transition-transform group-hover:scale-105">
                <Stethoscope className="w-5 h-5 text-primary-foreground" />
              </div>
              <span className="text-xl font-semibold text-foreground">
                MediBook
              </span>
            </Link>

            {/* Desktop Navigation */}
            <nav className="hidden md:flex items-center gap-8">
              <Link
                to="/"
                className="text-muted-foreground hover:text-foreground transition-colors"
              >
                Home
              </Link>
              {!user || user.role === "patient" ? (
                <Link
                  to="/doctors"
                  className="text-muted-foreground hover:text-foreground transition-colors"
                >
                  Find Doctors
                </Link>
              ) : null}
              {user && (
                <Link
                  to="/community"
                  className="text-muted-foreground hover:text-foreground transition-colors"
                >
                  Community
                </Link>
              )}
              <Link
                to="/about"
                className="text-muted-foreground hover:text-foreground transition-colors"
              >
                About
              </Link>
            </nav>

            {/* Desktop Auth Buttons */}
            <div className="hidden md:flex items-center gap-3">
              {user ? (
                <>
                  {user.role === "patient" && (
                    <Link
                      to="/appointments"
                      className="text-sm text-muted-foreground hover:text-foreground transition-colors"
                    >
                      My Appointments
                    </Link>
                  )}
                  {user.role === "doctor" && (
                    <Link
                      to="/dashboard"
                      className="text-sm text-muted-foreground hover:text-foreground transition-colors"
                    >
                      My Dashboard
                    </Link>
                  )}
                  {user.role === "admin" && (
                    <Link
                      to="/admin"
                      className="text-sm text-foreground font-medium hover:text-primary transition-colors"
                    >
                      Admin Panel
                    </Link>
                  )}
                  <span className="text-sm text-muted-foreground">
                    {user.name}
                  </span>
                  <Button variant="ghost" onClick={handleLogout}>
                    <LogOut className="w-4 h-4 mr-2" />
                    Logout
                  </Button>
                </>
              ) : (
                <>
                  <Button variant="ghost" onClick={openLogin}>
                    Sign In
                  </Button>
                  <Button onClick={openRegister}>Get Started</Button>
                </>
              )}
            </div>

            {/* Mobile Menu Button */}
            <button
              className="md:hidden p-2 text-foreground"
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            >
              {mobileMenuOpen ? (
                <X className="w-6 h-6" />
              ) : (
                <Menu className="w-6 h-6" />
              )}
            </button>
          </div>
        </div>

        {/* Mobile Menu */}
        {mobileMenuOpen && (
          <div className="md:hidden bg-background border-t border-border">
            <nav className="container mx-auto px-4 py-4 flex flex-col gap-4">
              <Link
                to="/"
                className="text-foreground py-2"
                onClick={() => setMobileMenuOpen(false)}
              >
                Home
              </Link>
              {!user || user.role === "patient" ? (
                <Link
                  to="/doctors"
                  className="text-foreground py-2"
                  onClick={() => setMobileMenuOpen(false)}
                >
                  Find Doctors
                </Link>
              ) : null}
              {user && (
                <Link
                  to="/community"
                  className="text-foreground py-2"
                  onClick={() => setMobileMenuOpen(false)}
                >
                  Community
                </Link>
              )}
              <Link
                to="/about"
                className="text-foreground py-2"
                onClick={() => setMobileMenuOpen(false)}
              >
                About
              </Link>
              <div className="flex flex-col gap-2 pt-4 border-t border-border">
                {user ? (
                  <>
                    <div className="text-sm text-muted-foreground px-2 py-2">
                      {user.name}
                    </div>
                    {user.role === "patient" && (
                      <Link
                        to="/appointments"
                        className="text-foreground py-2 px-2"
                        onClick={() => setMobileMenuOpen(false)}
                      >
                        My Appointments
                      </Link>
                    )}
                    {user.role === "doctor" && (
                      <Link
                        to="/dashboard"
                        className="text-foreground py-2 px-2"
                        onClick={() => setMobileMenuOpen(false)}
                      >
                        My Dashboard
                      </Link>
                    )}
                    <Button variant="ghost" onClick={handleLogout} className="w-full">
                      <LogOut className="w-4 h-4 mr-2" />
                      Logout
                    </Button>
                  </>
                ) : (
                  <>
                    <Button variant="ghost" onClick={openLogin} className="w-full">
                      Sign In
                    </Button>
                    <Button onClick={openRegister} className="w-full">
                      Get Started
                    </Button>
                  </>
                )}
              </div>
            </nav>
          </div>
        )}
      </header>

      <AuthDialog
        open={authDialogOpen}
        onOpenChange={setAuthDialogOpen}
        defaultMode={authMode}
        onAuthSuccess={handleAuthSuccess}
      />
    </>
  );
}
