
"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Plus, Bot, MessageSquare } from "lucide-react";
import { Button } from "@/components/ui/button";
import { MetricCard } from "@/components/dashboard/metric-card";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import api from "@/lib/api";

export default function DashboardPage() {
    const [stats, setStats] = useState({
        activeWorkers: 0,
        connectors: 0
    });

    useEffect(() => {
        // Fetch summary stats if backend supported it, for now mock/simple count
        // Real implementation would call /workers and /connectors to count
    }, []);

    return (
        <div className="space-y-8">
            {/* Metric Cards */}
            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
                <MetricCard title="Total Revenue" value="$45,231.89" trend="+20.1%" trendUp={true} />
                <MetricCard title="Ad Spend" value="$12,234.00" trend="+4.5%" trendUp={true} />
                <MetricCard title="ROAS" value="3.65" trend="+12%" trendUp={true} />
                <MetricCard title="Active Workers" value="3" trend="Stable" trendUp={true} />
            </div>

            {/* Quick Actions */}
            <div className="flex gap-4 overflow-x-auto pb-2">
                <Link href="/workers/new">
                    <Button className="gap-2 bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700">
                        <Plus className="h-4 w-4" /> Create AI Worker
                    </Button>
                </Link>
                <Link href="/connectors">
                    <Button variant="secondary" className="gap-2">
                        <Bot className="h-4 w-4" /> Connect Platform
                    </Button>
                </Link>
                <Button variant="outline" className="gap-2">
                    <MessageSquare className="h-4 w-4" /> Chat with AI
                </Button>
            </div>

            {/* Main Content Area */}
            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-7">

                {/* Activity Feed */}
                <Card className="col-span-4">
                    <CardHeader>
                        <CardTitle>AI Activity Feed</CardTitle>
                    </CardHeader>
                    <CardContent>
                        <div className="space-y-8">
                            {/* Mock Feed Items */}
                            <div className="flex">
                                <div className="mr-4 flex-shrink-0">
                                    <div className="h-10 w-10 rounded-full bg-blue-100 flex items-center justify-center text-blue-600 font-bold">S</div>
                                </div>
                                <div>
                                    <p className="text-sm font-medium text-gray-900">Sarah (Ad Specialist)</p>
                                    <p className="text-sm text-gray-500">Analyzed 12 campaigns and paused 2 low-performing ones.</p>
                                    <span className="text-xs text-gray-400">2 minutes ago</span>
                                </div>
                            </div>
                            <div className="flex">
                                <div className="mr-4 flex-shrink-0">
                                    <div className="h-10 w-10 rounded-full bg-green-100 flex items-center justify-center text-green-600 font-bold">M</div>
                                </div>
                                <div>
                                    <p className="text-sm font-medium text-gray-900">Mike (Copywriter)</p>
                                    <p className="text-sm text-gray-500">Drafted 5 new ad creatives for the Summer Sale.</p>
                                    <span className="text-xs text-gray-400">1 hour ago</span>
                                </div>
                            </div>
                        </div>
                    </CardContent>
                </Card>

                {/* Pending Actions / Approvals */}
                <Card className="col-span-3">
                    <CardHeader>
                        <CardTitle>Approvals Needed</CardTitle>
                    </CardHeader>
                    <CardContent>
                        <div className="space-y-4">
                            <div className="border rounded-lg p-4 bg-yellow-50 border-yellow-100">
                                <div className="flex justify-between items-start mb-2">
                                    <h4 className="font-medium text-yellow-900">Pause Campaign #9921</h4>
                                    <span className="text-xs bg-yellow-200 text-yellow-800 px-2 py-0.5 rounded">High Risk</span>
                                </div>
                                <p className="text-sm text-yellow-700 mb-4">ROAS dropped below 1.5 for 3 consecutive days.</p>
                                <div className="flex gap-2">
                                    <Button size="sm" className="bg-emerald-600 hover:bg-emerald-700 h-8">Approve</Button>
                                    <Button size="sm" variant="ghost" className="h-8">Reject</Button>
                                </div>
                            </div>
                        </div>
                        <p className="text-sm text-gray-500 text-center mt-4">No more pending approvals.</p>
                    </CardContent>
                </Card>
            </div>
        </div>
    );
}
