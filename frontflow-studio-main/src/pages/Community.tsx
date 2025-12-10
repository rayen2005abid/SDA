import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { MessageSquare, ThumbsUp, ThumbsDown, Plus, Search } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog';
import { Badge } from '@/components/ui/badge';
import { toast } from 'sonner';
import * as api from '@/lib/api';
import { Header } from '@/components/layout/Header';
import { Footer } from '@/components/layout/Footer';

export default function Community() {
    const navigate = useNavigate();
    const [questions, setQuestions] = useState<api.Question[]>([]);
    const [filteredQuestions, setFilteredQuestions] = useState<api.Question[]>([]);
    const [searchQuery, setSearchQuery] = useState('');
    const [isLoading, setIsLoading] = useState(true);
    const [isDialogOpen, setIsDialogOpen] = useState(false);

    // New question form
    const [newQuestion, setNewQuestion] = useState({ title: '', content: '' });

    // Get current user from localStorage
    const currentUser = JSON.parse(localStorage.getItem('user') || '{}');

    useEffect(() => {
        loadQuestions();
    }, []);

    useEffect(() => {
        // Filter questions based on search query
        if (searchQuery.trim() === '') {
            setFilteredQuestions(questions);
        } else {
            const query = searchQuery.toLowerCase();
            setFilteredQuestions(
                questions.filter(
                    (q) =>
                        q.title.toLowerCase().includes(query) ||
                        q.content.toLowerCase().includes(query) ||
                        q.user_name.toLowerCase().includes(query)
                )
            );
        }
    }, [searchQuery, questions]);

    const loadQuestions = async () => {
        try {
            setIsLoading(true);
            const data = await api.getAllQuestions();
            setQuestions(data);
            setFilteredQuestions(data);
        } catch (error: any) {
            toast.error('Failed to load questions: ' + error.message);
        } finally {
            setIsLoading(false);
        }
    };

    const handleCreateQuestion = async () => {
        if (!currentUser.id) {
            toast.error('Please log in to post a question');
            return;
        }

        if (newQuestion.title.trim().length < 5) {
            toast.error('Title must be at least 5 characters');
            return;
        }

        if (newQuestion.content.trim().length < 10) {
            toast.error('Content must be at least 10 characters');
            return;
        }

        try {
            await api.createQuestion({
                user_id: currentUser.id,
                title: newQuestion.title,
                content: newQuestion.content,
            });

            toast.success('Question posted successfully!');
            setNewQuestion({ title: '', content: '' });
            setIsDialogOpen(false);
            loadQuestions();
        } catch (error: any) {
            toast.error('Failed to post question: ' + error.message);
        }
    };

    const handleVoteQuestion = async (questionId: number, voteType: 'upvote' | 'downvote') => {
        if (!currentUser.id) {
            toast.error('Please log in to vote');
            return;
        }

        try {
            await api.voteQuestion(questionId, currentUser.id, voteType);
            loadQuestions();
        } catch (error: any) {
            toast.error('Failed to vote: ' + error.message);
        }
    };

    const formatDate = (dateString: string) => {
        const date = new Date(dateString);
        const now = new Date();
        const diffMs = now.getTime() - date.getTime();
        const diffMins = Math.floor(diffMs / 60000);
        const diffHours = Math.floor(diffMins / 60);
        const diffDays = Math.floor(diffHours / 24);

        if (diffMins < 60) return `${diffMins} minutes ago`;
        if (diffHours < 24) return `${diffHours} hours ago`;
        if (diffDays < 7) return `${diffDays} days ago`;
        return date.toLocaleDateString();
    };

    return (
        <div className="min-h-screen flex flex-col">
            <Header />
            <main className="flex-1 pt-24 pb-16">
                <div className="container mx-auto px-4">
                    {/* Header */}
                    <div className="mb-8">
                        <h1 className="text-3xl md:text-4xl font-bold text-foreground mb-2">Community Q&A</h1>
                        <p className="text-muted-foreground">Ask questions and share knowledge with the medical community</p>
                    </div>

                    {/* Search and Ask Question */}
                    <div className="flex gap-4 mb-6">
                        <div className="flex-1 relative">
                            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-muted-foreground h-5 w-5" />
                            <Input
                                type="text"
                                placeholder="Search questions..."
                                value={searchQuery}
                                onChange={(e) => setSearchQuery(e.target.value)}
                                className="pl-10"
                            />
                        </div>

                        {currentUser.role === 'patient' && (
                            <Dialog open={isDialogOpen} onOpenChange={setIsDialogOpen}>
                                <DialogTrigger asChild>
                                    <Button>
                                        <Plus className="h-4 w-4 mr-2" />
                                        Ask Question
                                    </Button>
                                </DialogTrigger>
                                <DialogContent className="sm:max-w-[600px]">
                                    <DialogHeader>
                                        <DialogTitle>Ask a Question</DialogTitle>
                                        <DialogDescription>
                                            Share your medical question with the community. Doctors and other patients can help answer.
                                        </DialogDescription>
                                    </DialogHeader>
                                    <div className="space-y-4 mt-4">
                                        <div>
                                            <label className="text-sm font-medium mb-2 block">Title</label>
                                            <Input
                                                placeholder="Brief summary of your question"
                                                value={newQuestion.title}
                                                onChange={(e) => setNewQuestion({ ...newQuestion, title: e.target.value })}
                                            />
                                        </div>
                                        <div>
                                            <label className="text-sm font-medium mb-2 block">Question Details</label>
                                            <Textarea
                                                placeholder="Provide more details about your question..."
                                                value={newQuestion.content}
                                                onChange={(e) => setNewQuestion({ ...newQuestion, content: e.target.value })}
                                                rows={6}
                                            />
                                        </div>
                                        <div className="flex justify-end gap-2">
                                            <Button variant="outline" onClick={() => setIsDialogOpen(false)}>
                                                Cancel
                                            </Button>
                                            <Button onClick={handleCreateQuestion}>
                                                Post Question
                                            </Button>
                                        </div>
                                    </div>
                                </DialogContent>
                            </Dialog>
                        )}
                    </div>

                    {/* Questions List */}
                    {isLoading ? (
                        <div className="text-center py-12">
                            <p className="text-muted-foreground">Loading questions...</p>
                        </div>
                    ) : filteredQuestions.length === 0 ? (
                        <Card>
                            <CardContent className="py-12 text-center">
                                <MessageSquare className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
                                <p className="text-muted-foreground">
                                    {searchQuery ? 'No questions found matching your search' : 'No questions yet. Be the first to ask!'}
                                </p>
                            </CardContent>
                        </Card>
                    ) : (
                        <div className="space-y-4">
                            {filteredQuestions.map((question) => (
                                <Card
                                    key={question.id}
                                    className="hover:shadow-lg transition-shadow cursor-pointer"
                                    onClick={() => navigate(`/community/${question.id}`)}
                                >
                                    <CardHeader>
                                        <div className="flex items-start justify-between">
                                            <div className="flex-1">
                                                <CardTitle className="text-xl mb-2">{question.title}</CardTitle>
                                                <CardDescription className="line-clamp-2">{question.content}</CardDescription>
                                            </div>
                                        </div>
                                    </CardHeader>
                                    <CardContent>
                                        <div className="flex items-center justify-between">
                                            <div className="flex items-center gap-4 text-sm text-muted-foreground">
                                                <span className="font-medium">{question.user_name}</span>
                                                <span>{formatDate(question.created_at)}</span>
                                                <Badge variant="secondary">
                                                    <MessageSquare className="h-3 w-3 mr-1" />
                                                    {question.answer_count} {question.answer_count === 1 ? 'answer' : 'answers'}
                                                </Badge>
                                            </div>
                                            <div className="flex items-center gap-2">
                                                <Button
                                                    size="sm"
                                                    variant="ghost"
                                                    onClick={(e) => {
                                                        e.stopPropagation();
                                                        handleVoteQuestion(question.id, 'upvote');
                                                    }}
                                                >
                                                    <ThumbsUp className="h-4 w-4" />
                                                </Button>
                                                <span className="font-semibold text-lg">{question.votes}</span>
                                                <Button
                                                    size="sm"
                                                    variant="ghost"
                                                    onClick={(e) => {
                                                        e.stopPropagation();
                                                        handleVoteQuestion(question.id, 'downvote');
                                                    }}
                                                >
                                                    <ThumbsDown className="h-4 w-4" />
                                                </Button>
                                            </div>
                                        </div>
                                    </CardContent>
                                </Card>
                            ))}
                        </div>
                    )}
                </div>
            </main>
            <Footer />
        </div>
    );
}
