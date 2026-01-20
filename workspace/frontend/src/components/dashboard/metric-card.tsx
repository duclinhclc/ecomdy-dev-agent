
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { ArrowUpRight, ArrowDownRight } from "lucide-react";

interface MetricCardProps {
    title: string;
    value: string;
    trend: string;
    trendUp: boolean;
    icon?: React.ReactNode;
}

export function MetricCard({ title, value, trend, trendUp }: MetricCardProps) {
    return (
        <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium text-muted-foreground uppercase tracking-wider">
                    {title}
                </CardTitle>
            </CardHeader>
            <CardContent>
                <div className="text-2xl font-bold">{value}</div>
                <div className="flex items-center mt-1">
                    {trendUp ? (
                        <ArrowUpRight className="h-4 w-4 text-emerald-500 mr-1" />
                    ) : (
                        <ArrowDownRight className="h-4 w-4 text-red-500 mr-1" />
                    )}
                    <p className={`text-xs ${trendUp ? 'text-emerald-500' : 'text-red-500'}`}>
                        {trend}
                    </p>
                    <span className="text-xs text-muted-foreground ml-1">vs last 7 days</span>
                </div>
            </CardContent>
        </Card>
    );
}
