import { useEffect, useState } from "react";
import { Header } from "@/components/layout/Header";
import { Footer } from "@/components/layout/Footer";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
    Table,
    TableBody,
    TableCell,
    TableHead,
    TableHeader,
    TableRow,
} from "@/components/ui/table";
import {
    getAdminStats,
    getAllUsers,
    deleteUser,
    getAllAppointments,
    deleteAppointmentAdmin,
    getAllReviews,
    deleteReviewAdmin,
    updateUserAdmin,
    getDoctorsWithLocation,
    type AdminStats,
    type AdminUser,
    type Appointment,
    type Review,
} from "@/lib/api";
import { Users, Calendar, UserCog, Search, Trash2, Loader2, Map as MapIcon, Edit, MessageSquare } from "lucide-react";
import DoctorsMap from "@/components/DoctorsMap";
import {
    Dialog,
    DialogContent,
    DialogHeader,
    DialogTitle,
    DialogFooter,
} from "@/components/ui/dialog";
import { Label } from "@/components/ui/label";
import { toast } from "sonner";

export default function AdminDashboard() {
    const [stats, setStats] = useState<AdminStats | null>(null);
    const [users, setUsers] = useState<AdminUser[]>([]);
    const [appointments, setAppointments] = useState<Appointment[]>([]);
    const [reviews, setReviews] = useState<Review[]>([]);
    const [mapDoctors, setMapDoctors] = useState<any[]>([]);
    const [loading, setLoading] = useState(true);
    const [userSearch, setUserSearch] = useState("");

    // Edit User State
    const [editingUser, setEditingUser] = useState<AdminUser | null>(null);
    const [editName, setEditName] = useState("");
    const [editEmail, setEditEmail] = useState("");

    const fetchData = async () => {
        try {
            setLoading(true);
            const [statsData, usersData, appointmentsData, reviewsData, mapData] = await Promise.all([
                getAdminStats(),
                getAllUsers(),
                getAllAppointments(),
                getAllReviews(),
                getDoctorsWithLocation()
            ]);
            setStats(statsData);
            setUsers(usersData);
            setAppointments(appointmentsData);
            setReviews(reviewsData);
            setMapDoctors(mapData);
        } catch (error) {
            toast.error("Failed to load admin data");
            console.error(error);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchData();
    }, []);

    const handleDeleteUser = async (userId: number) => {
        if (!confirm("Are you sure? This will delete all associated data (appointments, reviews, etc).")) return;
        try {
            await deleteUser(userId);
            toast.success("User deleted successfully");
            fetchData(); // Refresh all data
        } catch (error) {
            toast.error("Failed to delete user");
        }
    };

    const handleDeleteAppointment = async (aptId: number) => {
        if (!confirm("Are you sure you want to cancel/delete this appointment?")) return;
        try {
            await deleteAppointmentAdmin(aptId);
            toast.success("Appointment deleted successfully");
            fetchData();
        } catch (error) {
            toast.error("Failed to delete appointment");
        }
    };

    const handleDeleteReview = async (reviewId: number) => {
        if (!confirm("Are you sure you want to delete this review?")) return;
        try {
            await deleteReviewAdmin(reviewId);
            toast.success("Review deleted successfully");
            fetchData();
        } catch (error) {
            toast.error("Failed to delete review");
        }
    };

    const handleEditUser = (user: AdminUser) => {
        setEditingUser(user);
        setEditName(user.name);
        setEditEmail(user.email);
    };

    const submitEditUser = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!editingUser) return;

        try {
            await updateUserAdmin(editingUser.id, { name: editName, email: editEmail });
            toast.success("User updated successfully");
            setEditingUser(null);
            fetchData();
        } catch (error) {
            toast.error("Failed to update user");
        }
    };

    const filteredUsers = users.filter(user =>
        user.name.toLowerCase().includes(userSearch.toLowerCase()) ||
        user.email.toLowerCase().includes(userSearch.toLowerCase())
    );

    if (loading) {
        return (
            <div className="min-h-screen flex items-center justify-center">
                <Loader2 className="w-8 h-8 animate-spin text-primary" />
            </div>
        );
    }

    return (
        <div className="min-h-screen bg-gray-50 flex flex-col">
            <Header />
            <main className="flex-1 container mx-auto px-4 py-8 mt-16">
                <h1 className="text-3xl font-bold mb-8">Admin Dashboard</h1>

                {/* Stats Cards */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
                    <Card>
                        <CardHeader className="flex flex-row items-center justify-between pb-2 space-y-0">
                            <CardTitle className="text-sm font-medium">Total Users</CardTitle>
                            <Users className="w-4 h-4 text-muted-foreground" />
                        </CardHeader>
                        <CardContent>
                            <div className="text-2xl font-bold">{stats?.total_users || 0}</div>
                            <p className="text-xs text-muted-foreground">
                                {stats?.total_patients || 0} Patients, {stats?.total_doctors || 0} Doctors
                            </p>
                        </CardContent>
                    </Card>
                    <Card>
                        <CardHeader className="flex flex-row items-center justify-between pb-2 space-y-0">
                            <CardTitle className="text-sm font-medium">Appointments</CardTitle>
                            <Calendar className="w-4 h-4 text-muted-foreground" />
                        </CardHeader>
                        <CardContent>
                            <div className="text-2xl font-bold">{stats?.total_appointments || 0}</div>
                            <p className="text-xs text-muted-foreground">
                                {stats?.total_timeslots || 0} Time slots created
                            </p>
                        </CardContent>
                    </Card>
                    <Card>
                        <CardHeader className="flex flex-row items-center justify-between pb-2 space-y-0">
                            <CardTitle className="text-sm font-medium">Reviews</CardTitle>
                            <UserCog className="w-4 h-4 text-muted-foreground" />
                        </CardHeader>
                        <CardContent>
                            <div className="text-2xl font-bold">{stats?.total_reviews || 0}</div>
                            <p className="text-xs text-muted-foreground">Total patient reviews</p>
                        </CardContent>
                    </Card>
                </div>

                {/* Main Content Tabs */}
                <Tabs defaultValue="users" className="space-y-4">
                    <TabsList>
                        <TabsTrigger value="users">Manage Users</TabsTrigger>
                        <TabsTrigger value="appointments">All Appointments</TabsTrigger>
                        <TabsTrigger value="reviews">Reviews</TabsTrigger>
                        <TabsTrigger value="map">Doctor Map</TabsTrigger>
                    </TabsList>

                    <TabsContent value="users" className="space-y-4">
                        <div className="flex items-center gap-2">
                            <div className="relative flex-1 max-w-sm">
                                <Search className="absolute left-2 top-2.5 h-4 w-4 text-muted-foreground" />
                                <Input
                                    placeholder="Search users..."
                                    className="pl-8"
                                    value={userSearch}
                                    onChange={(e) => setUserSearch(e.target.value)}
                                />
                            </div>
                        </div>

                        <Card>
                            <Table>
                                <TableHeader>
                                    <TableRow>
                                        <TableHead>ID</TableHead>
                                        <TableHead>Name</TableHead>
                                        <TableHead>Email</TableHead>
                                        <TableHead>Role</TableHead>
                                        <TableHead className="text-right">Actions</TableHead>
                                    </TableRow>
                                </TableHeader>
                                <TableBody>
                                    {filteredUsers.map((user) => (
                                        <TableRow key={user.id}>
                                            <TableCell>{user.id}</TableCell>
                                            <TableCell className="font-medium">{user.name}</TableCell>
                                            <TableCell>{user.email}</TableCell>
                                            <TableCell className="capitalize">
                                                <span className={`px-2 py-1 rounded-full text-xs ${user.role === 'admin' ? 'bg-purple-100 text-purple-800' :
                                                    user.role === 'doctor' ? 'bg-blue-100 text-blue-800' :
                                                        'bg-green-100 text-green-800'
                                                    }`}>
                                                    {user.role}
                                                </span>
                                            </TableCell>
                                            <TableCell className="text-right">
                                                {user.role !== 'admin' && (
                                                    <>
                                                        <Button
                                                            variant="ghost"
                                                            size="sm"
                                                            onClick={() => handleEditUser(user)}
                                                            className="text-blue-600 hover:text-blue-700 hover:bg-blue-50 mr-1"
                                                        >
                                                            <Edit className="w-4 h-4" />
                                                        </Button>
                                                        <Button
                                                            variant="ghost"
                                                            size="sm"
                                                            onClick={() => handleDeleteUser(user.id)}
                                                            className="text-red-600 hover:text-red-700 hover:bg-red-50"
                                                        >
                                                            <Trash2 className="w-4 h-4" />
                                                        </Button>
                                                    </>
                                                )}
                                            </TableCell>
                                        </TableRow>
                                    ))}
                                </TableBody>
                            </Table>
                        </Card>
                    </TabsContent>

                    <TabsContent value="appointments">
                        <Card>
                            <Table>
                                <TableHeader>
                                    <TableRow>
                                        <TableHead>ID</TableHead>
                                        <TableHead>Date</TableHead>
                                        <TableHead>Doctor</TableHead>
                                        <TableHead>Patient</TableHead>
                                        <TableHead>Status</TableHead>
                                        <TableHead className="text-right">Actions</TableHead>
                                    </TableRow>
                                </TableHeader>
                                <TableBody>
                                    {appointments.map((apt) => (
                                        <TableRow key={apt.id}>
                                            <TableCell>{apt.id}</TableCell>
                                            <TableCell>
                                                <div className="flex flex-col">
                                                    <span className="font-medium">{apt.date}</span>
                                                    <span className="text-xs text-muted-foreground">{apt.start_time} - {apt.end_time}</span>
                                                </div>
                                            </TableCell>
                                            <TableCell>{(apt as any).doctor_name || 'Doctor'}</TableCell>
                                            <TableCell>{(apt as any).patient_name || 'Patient'}</TableCell>
                                            <TableCell>
                                                <span className={`px-2 py-1 rounded-full text-xs uppercase ${apt.status === 'confirmed' ? 'bg-green-100 text-green-800' :
                                                    apt.status === 'completed' ? 'bg-gray-100 text-gray-800' :
                                                        apt.status === 'pending' ? 'bg-yellow-100 text-yellow-800' :
                                                            'bg-red-100 text-red-800'
                                                    }`}>
                                                    {apt.status}
                                                </span>
                                            </TableCell>
                                            <TableCell className="text-right">
                                                <Button
                                                    variant="ghost"
                                                    size="sm"
                                                    onClick={() => handleDeleteAppointment(apt.id)}
                                                    className="text-red-600 hover:text-red-700 hover:bg-red-50"
                                                >
                                                    <Trash2 className="w-4 h-4" />
                                                </Button>
                                            </TableCell>
                                        </TableRow>
                                    ))}
                                </TableBody>
                            </Table>
                        </Card>
                    </TabsContent>

                    <TabsContent value="reviews">
                        <Card>
                            <Table>
                                <TableHeader>
                                    <TableRow>
                                        <TableHead>Date</TableHead>
                                        <TableHead>Doctor</TableHead>
                                        <TableHead>Patient</TableHead>
                                        <TableHead>Rating</TableHead>
                                        <TableHead>Comment</TableHead>
                                        <TableHead className="text-right">Actions</TableHead>
                                    </TableRow>
                                </TableHeader>
                                <TableBody>
                                    {reviews.map((review) => (
                                        <TableRow key={review.id}>
                                            <TableCell className="whitespace-nowrap">{new Date(review.created_at).toLocaleDateString()}</TableCell>
                                            <TableCell>{(review as any).doctor_name}</TableCell>
                                            <TableCell>{(review as any).patient_name}</TableCell>
                                            <TableCell>
                                                <div className="flex items-center gap-1">
                                                    <span className="font-bold">{review.rating}</span>
                                                    <span className="text-xs text-muted-foreground">/5</span>
                                                </div>
                                            </TableCell>
                                            <TableCell className="max-w-md truncate" title={review.comment}>
                                                {review.comment || <span className="text-muted-foreground italic">No comment</span>}
                                            </TableCell>
                                            <TableCell className="text-right">
                                                <Button
                                                    variant="ghost"
                                                    size="sm"
                                                    onClick={() => handleDeleteReview(review.id)}
                                                    className="text-red-600 hover:text-red-700 hover:bg-red-50"
                                                >
                                                    <Trash2 className="w-4 h-4" />
                                                </Button>
                                            </TableCell>
                                        </TableRow>
                                    ))}
                                    {reviews.length === 0 && (
                                        <TableRow>
                                            <TableCell colSpan={6} className="text-center py-8 text-muted-foreground">
                                                No reviews found
                                            </TableCell>
                                        </TableRow>
                                    )}
                                </TableBody>
                            </Table>
                        </Card>
                    </TabsContent>

                    <TabsContent value="map">
                        <Card>
                            <CardContent className="p-0">
                                <DoctorsMap doctors={mapDoctors} />
                            </CardContent>
                        </Card>
                    </TabsContent>
                </Tabs>

                {/* Edit User Dialog */}
                <Dialog open={!!editingUser} onOpenChange={(open) => !open && setEditingUser(null)}>
                    <DialogContent>
                        <DialogHeader>
                            <DialogTitle>Edit User</DialogTitle>
                        </DialogHeader>
                        <form onSubmit={submitEditUser} className="space-y-4">
                            <div className="space-y-2">
                                <Label htmlFor="edit-name">Full Name</Label>
                                <Input
                                    id="edit-name"
                                    value={editName}
                                    onChange={(e) => setEditName(e.target.value)}
                                    required
                                />
                            </div>
                            <div className="space-y-2">
                                <Label htmlFor="edit-email">Email</Label>
                                <Input
                                    id="edit-email"
                                    type="email"
                                    value={editEmail}
                                    onChange={(e) => setEditEmail(e.target.value)}
                                    required
                                />
                            </div>
                            <DialogFooter>
                                <Button type="button" variant="outline" onClick={() => setEditingUser(null)}>
                                    Cancel
                                </Button>
                                <Button type="submit">Save Changes</Button>
                            </DialogFooter>
                        </form>
                    </DialogContent>
                </Dialog>
            </main>
            <Footer />
        </div >
    );
}
