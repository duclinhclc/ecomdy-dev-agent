
"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { Activity, Settings, MessageSquare, PauseCircle, PlayCircle } from "lucide-react";

import api from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

export default function WorkerDetailPage() {
    const params = useParams();
    const [worker, setWorker] = useState<any>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetchWorker();
    }, [params.id]);

    const fetchWorker = async () => {
        try {
            const res = await api.get(`/workers/${params.id}`);
            setWorker(res.data);
        } catch (err) {
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    const toggleStatus = async () => {
        // Logic to toggle status (mock for now or implement endpoint)
        console.log("Toggle status");
    };

    if (loading) return <div>Loading worker details...</div>;
    if (!worker) return <div>Worker not found</div>;

    return (
        <div className="space-y-6">
            {/* Header */}
            <div className="flex justify-between items-start bg-white p-6 rounded-lg shadow-sm border border-gray-200">
                <div className="flex gap-4">
                    <div className="h-16 w-16 rounded-full bg-blue-100 flex items-center justify-center text-blue-700 font-bold text-2xl">
                        {worker.name[0]}
                    </div>
                    <div>
                        <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
                            {worker.name}
                            <Badge variant={worker.status === 'active' ? 'default' : 'secondary'}>
                                {worker.status}
                            </Badge>
                        </h1>
                        <p className="text-gray-500">{worker.role} • {worker.seniority} Level</p>
                    </div>
                </div>
                <div className="flex gap-2">
                    <Button variant="outline" onClick={toggleStatus}>
                        {worker.status === 'active' ? <PauseCircle className="mr-2 h-4 w-4" /> : <PlayCircle className="mr-2 h-4 w-4" />}
                        {worker.status === 'active' ? 'Pause' : 'Activate'}
                    </Button>
                    <Button>
                        <MessageSquare className="mr-2 h-4 w-4" /> Chat
                    </Button>
                </div>
            </div>

            {/* Tabs */}
            <Tabs defaultValue="overview" className="space-y-4">
                <TabsList>
                    <TabsTrigger value="overview">Overview</TabsTrigger>
                    <TabsTrigger value="activity">Activity Log</TabsTrigger>
                    <TabsTrigger value="settings">Configuration</TabsTrigger>
                </TabsList>

                <TabsContent value="overview" className="space-y-4">
                    <div className="grid gap-4 md:grid-cols-3">
                        <Card>
                            <CardHeader className="pb-2">
                                <CardTitle className="text-sm font-medium text-gray-500">Total Actions</CardTitle>
                            </CardHeader>
                            <CardContent>
                                <div className="text-2xl font-bold">142</div>
                            </CardContent>
                        </Card>
                        <Card>
                            <CardHeader className="pb-2">
                                <CardTitle className="text-sm font-medium text-gray-500">Avg. Response Time</CardTitle>
                            </CardHeader>
                            <CardContent>
                                <div className="text-2xl font-bold">1.2s</div>
                            </CardContent>
                        </Card>
                        <Card>
                            <CardHeader className="pb-2">
                                <CardTitle className="text-sm font-medium text-gray-500">Efficiency Score</CardTitle>
                            </CardHeader>
                            <CardContent>
                                <div className="text-2xl font-bold text-green-600">94%</div>
                            </CardContent>
                        </Card>
                    </div>

                    <Card>
                        <CardHeader>
                            <CardTitle>Recent Activity</CardTitle>
                        </CardHeader>
                        <CardContent>
                            <p className="text-gray-500 text-sm">No recent activity logged.</p>
                        </CardContent>
                    </Card>
                </TabsContent>

                <TabsContent value="activity">
                    <Card>
                        <CardHeader>
                            <CardTitle>Activity Log</CardTitle>
                            <CardDescription>Detailed history of actions performed by {worker.name}.</CardDescription>
                        </CardHeader>
                        <CardContent>
                            {/* List of action requests */}
                            <p className="text-gray-500">Coming soon.</p>
                        </CardContent>
                    </Card>
                </TabsContent>

                <TabsContent value="settings">
                    <Card>
                        <CardHeader>
                            <CardTitle>Configuration</CardTitle>
                            <CardDescription>Edit personality, KPIs, and permissions.</CardDescription>
                        </CardHeader>
                        <CardContent className="space-y-4">
                            <div>
                                <h4 className="font-medium text-sm text-gray-900 mb-1">Responsibilities</h4>
                                <div className="flex flex-wrap gap-2">
                                    {worker.responsibilities?.map((r: string, i: number) => (
                                        <Badge key={i} variant="secondary">{r}</Badge>
                                    ))}
                                </div>
                            </div>
                            <div>
                                <h4 className="font-medium text-sm text-gray-900 mb-1">Personality</h4>
                                <p className="text-gray-700 text-sm">{worker.personality?.tone || "Standard"}</p>
                            </div>
                        </CardContent>
                    </Card>
                </TabsContent>
            </Tabs>

        </div>
    );
}
