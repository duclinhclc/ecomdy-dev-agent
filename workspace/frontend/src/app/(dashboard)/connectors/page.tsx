
"use client";

import { useEffect, useState } from "react";
import { ConnectorCard, ConnectorStatus } from "@/components/connectors/connector-card";
import api from "@/lib/api";

type ConnectorData = {
    id: number;
    platform: string;
    is_active: boolean;
};

const AVAILABLE_PLATFORMS = [
    {
        id: "tiktok",
        name: "TikTok Ads",
        description: "Sync video campaigns and audience insights.",
        color: "bg-black"
    },
    {
        id: "shopify",
        name: "Shopify",
        description: "Import product catalog and sales data.",
        color: "bg-green-600"
    },
    {
        id: "meta",
        name: "Meta Ads",
        description: "Manage Facebook and Instagram campaigns.",
        color: "bg-blue-600"
    },
    {
        id: "google",
        name: "Google Ads",
        description: "Search and YouTube campaign data.",
        color: "bg-red-500"
    },
];

export default function ConnectorsPage() {
    const [activeConnectors, setActiveConnectors] = useState<ConnectorData[]>([]);
    const [loading, setLoading] = useState(true);

    const fetchConnectors = async () => {
        try {
            const res = await api.get("/connectors/");
            setActiveConnectors(res.data);
        } catch (err) {
            console.error("Failed to fetch connectors", err);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchConnectors();
    }, []);

    const getStatus = (platformId: string): ConnectorStatus => {
        const conn = activeConnectors.find(c => c.platform === platformId);
        if (conn?.is_active) return "active";
        //   if (conn && !conn.is_active) return "error"; // Example logic
        return "inactive";
    };

    return (
        <div className="space-y-6">
            <div>
                <h2 className="text-3xl font-bold tracking-tight">Integrations</h2>
                <p className="text-muted-foreground">Connect your marketing platforms to empower your AI workers.</p>
            </div>

            <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
                {AVAILABLE_PLATFORMS.map((platform) => (
                    <ConnectorCard
                        key={platform.id}
                        platform={platform.id}
                        name={platform.name}
                        description={platform.description}
                        logoColor={platform.color}
                        initialStatus={getStatus(platform.id)}
                        onStatusChange={fetchConnectors}
                    />
                ))}
            </div>
        </div>
    );
}
