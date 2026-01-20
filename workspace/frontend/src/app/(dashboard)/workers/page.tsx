
"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Plus, User, MoreHorizontal, MessageSquare } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import api from "@/lib/api";

type Worker = {
    id: number;
    name: string;
    role: string;
    seniority: string;
    status: string;
};

export default function WorkersPage() {
    const [workers, setWorkers] = useState<Worker[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetchWorkers();
    }, []);

    const fetchWorkers = async () => {
        try {
            const res = await api.get("/workers/");
            setWorkers(res.data);
        } catch (err) {
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="space-y-6">
            <div className="flex justify-between items-center">
                <div>
                    <h2 className="text-3xl font-bold tracking-tight">AI Workers</h2>
                    <p className="text-muted-foreground">Manage your digital workforce.</p>
                </div>
                <Link href="/workers/new">
                    <Button className="gap-2">
                        <Plus className="h-4 w-4" /> Hire New Worker
                    </Button>
                </Link>
            </div>

            {loading ? (
                <div className="text-center py-10">Loading workers...</div>
            ) : workers.length === 0 ? (
                <div className="text-center py-20 border rounded-lg bg-gray-50 border-dashed">
                    <User className="h-12 w-12 mx-auto text-gray-300 mb-4" />
                    <h3 className="text-lg font-medium text-gray-900">No Workers Found</h3>
                    <p className="text-gray-500 mb-6">You haven't hired any AI workers yet.</p>
                    <Link href="/workers/new">
                        <Button>Hire Your First Worker</Button>
                    </Link>
                </div>
            ) : (
                <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
                    {workers.map((worker) => (
                        <Card key={worker.id} className="hover:shadow-md transition-shadow">
                            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                                <CardTitle className="text-lg font-bold">{worker.name}</CardTitle>
                                <Badge variant={worker.status === 'active' ? 'default' : 'secondary'}>
                                    {worker.status}
                                </Badge>
                            </CardHeader>
                            <CardContent>
                                <div className="flex items-center space-x-4 mt-2">
                                    <div className="h-12 w-12 rounded-full bg-indigo-100 flex items-center justify-center text-indigo-700 font-bold text-lg">
                                        {worker.name[0]}
                                    </div>
                                    <div>
                                        <p className="font-medium text-gray-900">{worker.role}</p>
                                        <p className="text-sm text-gray-500 capitalize">{worker.seniority} Level</p>
                                    </div>
                                </div>
                            </CardContent>
                            <CardFooter className="flex justify-between">
                                <Link href={`/workers/${worker.id}`}>
                                    <Button variant="outline" size="sm">Manage</Button>
                                </Link>
                                <Button variant="ghost" size="sm">
                                    <MessageSquare className="h-4 w-4 mr-2" /> Chat
                                </Button>
                            </CardFooter>
                        </Card>
                    ))}
                </div>
            )}
        </div>
    );
}
