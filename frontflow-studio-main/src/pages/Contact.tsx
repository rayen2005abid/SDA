import { Header } from "@/components/layout/Header";
import { Footer } from "@/components/layout/Footer";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Users, Heart, Code } from "lucide-react";

export default function Contact() {
    const teamMembers = [
        "Rayen Abid",
        "Omar Agrebi",
        "Mazen Fehri",
        "Razi Hmaied",
        "Rayen Zaibi"
    ];

    return (
        <div className="min-h-screen flex flex-col">
            <Header />
            <main className="flex-1 container mx-auto px-4 py-8 mt-16">
                <div className="max-w-2xl mx-auto space-y-8">
                    <div className="text-center space-y-4">
                        <h1 className="text-4xl font-bold tracking-tight">Contact The Team</h1>
                        <p className="text-muted-foreground text-lg">
                            We are a passionate team of developers building the future of healthcare.
                        </p>
                    </div>

                    <Card className="border-2 border-primary/10 shadow-lg">
                        <CardHeader className="text-center pb-2">
                            <CardTitle className="flex items-center justify-center gap-2 text-2xl">
                                <Code className="w-6 h-6 text-primary" />
                                Implementation Team
                            </CardTitle>
                        </CardHeader>
                        <CardContent className="space-y-6 pt-6">
                            <ul className="space-y-4">
                                {teamMembers.map((member, index) => (
                                    <li key={index} className="flex items-center justify-center gap-3 p-3 bg-muted/30 rounded-lg hover:bg-muted/60 transition-colors">
                                        <Users className="w-5 h-5 text-muted-foreground" />
                                        <span className="font-medium text-lg">{member}</span>
                                    </li>
                                ))}
                            </ul>

                            <div className="pt-8 border-t border-border">
                                <div className="flex flex-col items-center gap-3 animate-pulse">
                                    <span className="text-lg font-semibold bg-gradient-to-r from-pink-500 to-violet-500 bg-clip-text text-transparent">
                                        Made by HIDE STUDENTS
                                    </span>
                                    <Heart className="w-8 h-8 text-pink-500 fill-pink-500" />
                                    <p className="text-xs text-muted-foreground italic">
                                        With love and caffeine ☕
                                    </p>
                                </div>
                            </div>
                        </CardContent>
                    </Card>
                </div>
            </main>
            <Footer />
        </div>
    );
}
