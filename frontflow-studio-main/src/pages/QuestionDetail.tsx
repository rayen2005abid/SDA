import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { ArrowLeft, ThumbsUp, ThumbsDown, Check, MessageSquare } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Textarea } from '@/components/ui/textarea';
import { Badge } from '@/components/ui/badge';
import { toast } from 'sonner';
import * as api from '@/lib/api';
import { Header } from '@/components/layout/Header';
import { Footer } from '@/components/layout/Footer';

export default function QuestionDetail() {
    const { questionId } = useParams<{ questionId: string }>();
    const navigate = useNavigate();
    const [question, setQuestion] = useState<api.Question | null>(null);
    const [answerContent, setAnswerContent] = useState('');
    const [isLoading, setIsLoading] = useState(true);

    const currentUser = JSON.parse(localStorage.getItem('user') || '{}');

    useEffect(() => {
        if (questionId) {
            loadQuestion();
        }
    }, [questionId]);

    const loadQuestion = async () => {
        try {
            setIsLoading(true);
            const data = await api.getQuestionById(Number(questionId));
            setQuestion(data);
        } catch (error: any) {
            toast.error('Failed to load question: ' + error.message);
            navigate('/community');
        } finally {
            setIsLoading(false);
        }
    };

    const handlePostAnswer = async () => {
        if (!currentUser.id) {
            toast.error('Please log in to post an answer');
            return;
        }

        if (answerContent.trim().length < 10) {
            toast.error('Answer must be at least 10 characters');
            return;
        }

        try {
            await api.postAnswer(Number(questionId), {
                user_id: currentUser.id,
                content: answerContent,
            });

            toast.success('Answer posted successfully!');
            setAnswerContent('');
            loadQuestion();
        } catch (error: any) {
            toast.error('Failed to post answer: ' + error.message);
        }
    };

    const handleVoteQuestion = async (voteType: 'upvote' | 'downvote') => {
        if (!currentUser.id) {
            toast.error('Please log in to vote');
            return;
        }

        try {
            await api.voteQuestion(Number(questionId), currentUser.id, voteType);
            loadQuestion();
        } catch (error: any) {
            toast.error('Failed to vote: ' + error.message);
        }
    };

    const handleVoteAnswer = async (answerId: number, voteType: 'upvote' | 'downvote') => {
        if (!currentUser.id) {
            toast.error('Please log in to vote');
            return;
        }

        try {
            await api.voteAnswer(answerId, currentUser.id, voteType);
            loadQuestion();
        } catch (error: any) {
            toast.error('Failed to vote: ' + error.message);
        }
    };

    const handleAcceptAnswer = async (answerId: number) => {
        if (!currentUser.id) {
            toast.error('Please log in');
            return;
        }

        if (question && currentUser.id !== question.user_id) {
            toast.error('Only the question author can accept answers');
            return;
        }

        try {
            await api.acceptAnswer(answerId, Number(questionId));
            toast.success('Answer accepted!');
            loadQuestion();
        } catch (error: any) {
            toast.error('Failed to accept answer: ' + error.message);
        }
    };

    const formatDate = (dateString: string) => {
        const date = new Date(dateString);
        return date.toLocaleString();
    };

    if (isLoading) {
        return (
            <div className="min-h-screen flex flex-col">
                <Header />
                <main className="flex-1 pt-24 pb-16">
                    <div className="container mx-auto px-4">
                        <p className="text-center py-12 text-muted-foreground">Loading question...</p>
                    </div>
                </main>
                <Footer />
            </div>
        );
    }

    if (!question) {
        return null;
    }

    return (
        <div className="min-h-screen flex flex-col">
            <Header />
            <main className="flex-1 pt-24 pb-16">
                <div className="container mx-auto px-4 max-w-4xl">
                    {/* Back Button */}
                    <Button
                        variant="ghost"
                        onClick={() => navigate('/community')}
                        className="mb-6"
                    >
                        <ArrowLeft className="h-4 w-4 mr-2" />
                        Back to Community
                    </Button>

                    {/* Question Card */}
                    <Card className="mb-6">
                        <CardHeader>
                            <div className="flex items-start justify-between">
                                <div className="flex-1">
                                    <CardTitle className="text-2xl mb-4">{question.title}</CardTitle>
                                    <p className="text-foreground whitespace-pre-wrap">{question.content}</p>
                                </div>
                                <div className="flex flex-col items-center gap-2 ml-4">
                                    <Button
                                        size="sm"
                                        variant="ghost"
                                        onClick={() => handleVoteQuestion('upvote')}
                                    >
                                        <ThumbsUp className="h-5 w-5" />
                                    </Button>
                                    <span className="font-bold text-xl">{question.votes}</span>
                                    <Button
                                        size="sm"
                                        variant="ghost"
                                        onClick={() => handleVoteQuestion('downvote')}
                                    >
                                        <ThumbsDown className="h-5 w-5" />
                                    </Button>
                                </div>
                            </div>
                        </CardHeader>
                        <CardContent>
                            <div className="flex items-center gap-2 text-sm text-muted-foreground">
                                <span className="font-medium">{question.user_name}</span>
                                <span>•</span>
                                <span>{formatDate(question.created_at)}</span>
                            </div>
                        </CardContent>
                    </Card>

                    {/* Answers Section */}
                    <div className="mb-6">
                        <h2 className="text-2xl font-bold mb-4 text-foreground">
                            {question.answers?.length || 0} {question.answers?.length === 1 ? 'Answer' : 'Answers'}
                        </h2>

                        <div className="space-y-4">
                            {question.answers?.map((answer) => (
                                <Card
                                    key={answer.id}
                                    className={answer.is_accepted ? 'border-2 border-green-500' : ''}
                                >
                                    <CardContent className="pt-6">
                                        <div className="flex items-start gap-4">
                                            <div className="flex flex-col items-center gap-2">
                                                <Button
                                                    size="sm"
                                                    variant="ghost"
                                                    onClick={() => handleVoteAnswer(answer.id, 'upvote')}
                                                >
                                                    <ThumbsUp className="h-4 w-4" />
                                                </Button>
                                                <span className="font-semibold">{answer.votes}</span>
                                                <Button
                                                    size="sm"
                                                    variant="ghost"
                                                    onClick={() => handleVoteAnswer(answer.id, 'downvote')}
                                                >
                                                    <ThumbsDown className="h-4 w-4" />
                                                </Button>
                                                {question.user_id === currentUser.id && !answer.is_accepted && (
                                                    <Button
                                                        size="sm"
                                                        variant="outline"
                                                        onClick={() => handleAcceptAnswer(answer.id)}
                                                        className="mt-2"
                                                    >
                                                        <Check className="h-4 w-4" />
                                                    </Button>
                                                )}
                                                {answer.is_accepted && (
                                                    <Badge className="bg-green-500 mt-2">
                                                        <Check className="h-3 w-3 mr-1" />
                                                        Accepted
                                                    </Badge>
                                                )}
                                            </div>
                                            <div className="flex-1">
                                                <p className="text-foreground whitespace-pre-wrap mb-4">{answer.content}</p>
                                                <div className="flex items-center gap-2 text-sm text-muted-foreground">
                                                    <span className="font-medium">{answer.user_name}</span>
                                                    <Badge variant="secondary">{answer.user_role}</Badge>
                                                    <span>•</span>
                                                    <span>{formatDate(answer.created_at)}</span>
                                                </div>
                                            </div>
                                        </div>
                                    </CardContent>
                                </Card>
                            ))}
                        </div>
                    </div>

                    {/* Post Answer */}
                    {currentUser.id && (
                        <Card>
                            <CardHeader>
                                <CardTitle>Your Answer</CardTitle>
                            </CardHeader>
                            <CardContent>
                                <Textarea
                                    placeholder="Write your answer here..."
                                    value={answerContent}
                                    onChange={(e) => setAnswerContent(e.target.value)}
                                    rows={6}
                                    className="mb-4"
                                />
                                <Button onClick={handlePostAnswer}>
                                    <MessageSquare className="h-4 w-4 mr-2" />
                                    Post Answer
                                </Button>
                            </CardContent>
                        </Card>
                    )}
                </div>
            </main>
            <Footer />
        </div>
    );
}
