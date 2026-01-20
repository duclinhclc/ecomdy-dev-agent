
"use client";

import { useState } from "react";
import { Check, Loader2, Settings, AlertCircle, RefreshCw } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardFooter, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Progress } from "@/components/ui/progress";
import api from "@/lib/api";

export type ConnectorStatus = "active" | "inactive" | "error";

interface ConnectorCardProps {
    platform: string;
    name: string;
    description: string;
    initialStatus: ConnectorStatus;
    logoColor: string;
    onStatusChange: () => void;
}

export function ConnectorCard({ platform, name, description, initialStatus, logoColor, onStatusChange }: ConnectorCardProps) {
    const [isDialogOpen, setIsDialogOpen] = useState(false);
    const [connectionStep, setConnectionStep] = useState(0); // 0: Consent, 1: Connecting, 2: Success
    const [isLoading, setIsLoading] = useState(false);

    const startConnection = () => {
        setIsDialogOpen(true);
        setConnectionStep(0);
    };

    const proceedToConnect = async () => {
        setConnectionStep(1);

        // Simulate OAuth Redirect & Callback delay
        setTimeout(async () => {
            try {
                // Call Backend to "create" the connector (simulating OAuth success)
                await api.post("/connectors/", {
                    platform: platform.toLowerCase(),
                    name: `${name} Account`,
                    config: { "auth_token": "mock_token_123" }
                });

                setConnectionStep(2);
                onStatusChange();
            } catch (error) {
                console.error("Connection failed", error);
                // Handle error in UI
            }
        }, 2000);
    };

    const closeDialog = () => {
        setIsDialogOpen(false);
    };

    return (
        <>
            <Card>
                <CardHeader className="flex flex-row items-center gap-4">
                    <div className={`h-12 w-12 rounded-lg flex items-center justify-center text-white font-bold text-xl ${logoColor}`}>
                        {name[0]}
                    </div>
                    <div className="flex-1">
                        <div className="flex justify-between items-start">
                            <CardTitle className="text-lg">{name}</CardTitle>
                            {initialStatus === 'active' && <Badge className="bg-green-100 text-green-700 hover:bg-green-100">Active</Badge>}
                            {initialStatus === 'inactive' && <Badge variant="outline">Available</Badge>}
                            {initialStatus === 'error' && <Badge variant="destructive">Error</Badge>}
                        </div>
                        <CardDescription className="line-clamp-1">{description}</CardDescription>
                    </div>
                </CardHeader>
                <CardContent>
                    {initialStatus === 'active' ? (
                        <div className="text-sm text-gray-500 flex items-center gap-2">
                            <RefreshCw className="h-3 w-3" /> Last synced: 10 mins ago
                        </div>
                    ) : (
                        <p className="text-sm text-gray-500">Connect to sync campaigns, ads, and performance data.</p>
                    )}
                </CardContent>
                <CardFooter>
                    {initialStatus === 'active' ? (
                        <div className="flex w-full gap-2">
                            <Button variant="outline" className="w-full" size="sm">Sync Now</Button>
                            <Button variant="ghost" size="icon"><Settings className="h-4 w-4" /></Button>
                        </div>
                    ) : (
                        <Button className="w-full" onClick={startConnection}>
                            Connect {name}
                        </Button>
                    )}
                </CardFooter>
            </Card>

            <Dialog open={isDialogOpen} onOpenChange={setIsDialogOpen}>
                <DialogContent className="sm:max-w-[425px]">
                    {connectionStep === 0 && (
                        <>
                            <DialogHeader>
                                <DialogTitle>Connect {name}</DialogTitle>
                                <DialogDescription>
                                    You will be redirected to {name} to authorize Ecomdy AI.
                                </DialogDescription>
                            </DialogHeader>
                            <div className="py-4">
                                <h4 className="text-sm font-medium mb-2">Requested Permissions:</h4>
                                <ul className="text-sm text-gray-500 space-y-1 list-disc pl-4">
                                    <li>Read ad campaigns and ad sets</li>
                                    <li>Read performance insights</li>
                                    <li>Manage ad status (Pause/Active)</li>
                                </ul>
                            </div>
                            <DialogFooter>
                                <Button variant="outline" onClick={closeDialog}>Cancel</Button>
                                <Button onClick={proceedToConnect}>Continue to {name}</Button>
                            </DialogFooter>
                        </>
                    )}

                    {connectionStep === 1 && (
                        <div className="py-10 flex flex-col items-center justify-center space-y-4">
                            <Loader2 className="h-10 w-10 animate-spin text-blue-600" />
                            <div className="text-center">
                                <h3 className="font-medium">Connecting...</h3>
                                <p className="text-sm text-gray-500">Verifying credentials and permissions.</p>
                            </div>
                            <Progress value={66} className="w-[60%]" />
                        </div>
                    )}

                    {connectionStep === 2 && (
                        <div className="py-10 flex flex-col items-center justify-center space-y-4">
                            <div className="h-12 w-12 bg-green-100 rounded-full flex items-center justify-center text-green-600">
                                <Check className="h-6 w-6" />
                            </div>
                            <div className="text-center">
                                <h3 className="font-medium text-lg">Connected Successfully!</h3>
                                <p className="text-sm text-gray-500">{name} is now integrated with Ecomdy AI.</p>
                            </div>
                            <Button onClick={closeDialog} className="w-full mt-4">Done</Button>
                        </div>
                    )}
                </DialogContent>
            </Dialog>
        </>
    );
}
