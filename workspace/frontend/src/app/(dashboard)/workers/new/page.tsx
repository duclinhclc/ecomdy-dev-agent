
"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import * as z from "zod";
import { Check, ChevronsRight, Bot, Zap, Brain } from "lucide-react";

import api from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group";
import {
    Form,
    FormControl,
    FormDescription,
    FormField,
    FormItem,
    FormLabel,
    FormMessage,
} from "@/components/ui/form";
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from "@/components/ui/card";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";


const formSchema = z.object({
    name: z.string().min(2, { message: "Name must be at least 2 characters." }),
    role: z.string().min(1, { message: "Please select a role." }),
    seniority: z.string(),
    personality: z.string().optional(),
    responsibilities: z.string().optional(), // Comma separated
});

const steps = [
    { id: 1, name: "Identity", icon: Bot },
    { id: 2, name: "Intelligence", icon: Brain },
    { id: 3, name: "Review", icon: Check },
];

export default function CreateWorkerPage() {
    const router = useRouter();
    const [currentStep, setCurrentStep] = useState(1);
    const [loading, setLoading] = useState(false);

    const form = useForm<z.infer<typeof formSchema>>({
        resolver: zodResolver(formSchema),
        defaultValues: {
            name: "",
            role: "",
            seniority: "junior",
            personality: "Professional and data-driven",
            responsibilities: "Monitor campaigns, Optimize budget",
        },
    });

    async function onSubmit(values: z.infer<typeof formSchema>) {
        setLoading(true);
        try {
            const payload = {
                name: values.name,
                role: values.role,
                seniority: values.seniority,
                personality: { tone: values.personality },
                responsibilities: values.responsibilities?.split(",").map(s => s.trim()) || []
            };

            await api.post("/workers/", payload);
            router.push("/workers");
        } catch (error) {
            console.error("Failed to create worker", error);
        } finally {
            setLoading(false);
        }
    }

    const nextStep = () => {
        const fieldsToValidate = currentStep === 1 ? ['name', 'role', 'seniority'] : [];
        // @ts-ignore
        form.trigger(fieldsToValidate).then((isValid) => {
            if (isValid) setCurrentStep((prev) => Math.min(prev + 1, steps.length));
        });
    };

    const prevStep = () => setCurrentStep((prev) => Math.max(prev - 1, 1));

    return (
        <div className="max-w-2xl mx-auto py-10">
            <div className="mb-8">
                <h2 className="text-2xl font-bold tracking-tight">Hire New AI Worker</h2>
                <p className="text-muted-foreground">Define the role and personality of your new digital employee.</p>
            </div>

            {/* Stepper */}
            <div className="flex justify-between mb-8 relative">
                <div className="absolute top-1/2 left-0 w-full h-0.5 bg-gray-200 -z-10 transform -translate-y-1/2" />
                {steps.map((step) => (
                    <div key={step.id} className={`flex flex-col items-center bg-gray-50 px-2`}>
                        <div className={`h-8 w-8 rounded-full flex items-center justify-center border-2 ${currentStep >= step.id ? 'border-primary bg-primary text-white' : 'border-gray-300 bg-white text-gray-400'
                            }`}>
                            <step.icon className="h-4 w-4" />
                        </div>
                        <span className={`text-xs mt-1 ${currentStep >= step.id ? 'text-primary font-medium' : 'text-gray-500'}`}>
                            {step.name}
                        </span>
                    </div>
                ))}
            </div>

            <Form {...form}>
                <form onSubmit={form.handleSubmit(onSubmit)}>

                    {/* Step 1: Identity */}
                    {currentStep === 1 && (
                        <Card>
                            <CardHeader>
                                <CardTitle>Worker Identity</CardTitle>
                            </CardHeader>
                            <CardContent className="space-y-6">
                                <FormField
                                    control={form.control}
                                    name="name"
                                    render={({ field }) => (
                                        <FormItem>
                                            <FormLabel>Name</FormLabel>
                                            <FormControl>
                                                <Input placeholder="e.g. Sarah" {...field} />
                                            </FormControl>
                                            <FormMessage />
                                        </FormItem>
                                    )}
                                />

                                <FormField
                                    control={form.control}
                                    name="role"
                                    render={({ field }) => (
                                        <FormItem>
                                            <FormLabel>Role</FormLabel>
                                            <div className="grid grid-cols-2 gap-4">
                                                {['Ad Specialist', 'Copywriter', 'Data Analyst', 'Creative Director'].map((role) => (
                                                    <div
                                                        key={role}
                                                        className={`border rounded-lg p-4 cursor-pointer hover:bg-gray-50 transition-colors ${field.value === role ? 'border-primary ring-1 ring-primary bg-blue-50' : ''}`}
                                                        onClick={() => field.onChange(role)}
                                                    >
                                                        <div className="font-medium">{role}</div>
                                                    </div>
                                                ))}
                                            </div>
                                            <FormMessage />
                                        </FormItem>
                                    )}
                                />

                                <FormField
                                    control={form.control}
                                    name="seniority"
                                    render={({ field }) => (
                                        <FormItem>
                                            <FormLabel>Seniority Level</FormLabel>
                                            <Select onValueChange={field.onChange} defaultValue={field.value}>
                                                <FormControl>
                                                    <SelectTrigger>
                                                        <SelectValue placeholder="Select seniority" />
                                                    </SelectTrigger>
                                                </FormControl>
                                                <SelectContent>
                                                    <SelectItem value="junior">Junior (Follows instructions strictly)</SelectItem>
                                                    <SelectItem value="mid">Mid-Level (Balanced autonomy)</SelectItem>
                                                    <SelectItem value="senior">Senior (High autonomy, strategic)</SelectItem>
                                                </SelectContent>
                                            </Select>
                                            <FormMessage />
                                        </FormItem>
                                    )}
                                />
                            </CardContent>
                        </Card>
                    )}

                    {/* Step 2: Intelligence */}
                    {currentStep === 2 && (
                        <Card>
                            <CardHeader>
                                <CardTitle>Intelligence Configuration</CardTitle>
                            </CardHeader>
                            <CardContent className="space-y-6">
                                <FormField
                                    control={form.control}
                                    name="responsibilities"
                                    render={({ field }) => (
                                        <FormItem>
                                            <FormLabel>Key Responsibilities (Comma separated)</FormLabel>
                                            <FormControl>
                                                <Textarea placeholder="e.g. Monitor ROAS, Pause losing ads, Scale winning ads" {...field} />
                                            </FormControl>
                                            <FormMessage />
                                        </FormItem>
                                    )}
                                />

                                <FormField
                                    control={form.control}
                                    name="personality"
                                    render={({ field }) => (
                                        <FormItem>
                                            <FormLabel>Personality & Tone</FormLabel>
                                            <FormControl>
                                                <Input placeholder="e.g. Professional, Data-driven, Cautious" {...field} />
                                            </FormControl>
                                            <FormDescription>
                                                How the AI communicates and behaves.
                                            </FormDescription>
                                            <FormMessage />
                                        </FormItem>
                                    )}
                                />
                            </CardContent>
                        </Card>
                    )}

                    {/* Step 3: Review */}
                    {currentStep === 3 && (
                        <Card>
                            <CardHeader>
                                <CardTitle>Review & Hire</CardTitle>
                            </CardHeader>
                            <CardContent className="space-y-4">
                                <div className="bg-gray-50 p-4 rounded-lg space-y-2">
                                    <div className="flex justify-between">
                                        <span className="text-gray-500">Name:</span>
                                        <span className="font-medium">{form.getValues("name")}</span>
                                    </div>
                                    <div className="flex justify-between">
                                        <span className="text-gray-500">Role:</span>
                                        <span className="font-medium">{form.getValues("role")}</span>
                                    </div>
                                    <div className="flex justify-between">
                                        <span className="text-gray-500">Seniority:</span>
                                        <span className="font-medium capitalize">{form.getValues("seniority")}</span>
                                    </div>
                                </div>
                            </CardContent>
                        </Card>
                    )}

                    {/* Actions */}
                    <div className="flex justify-between mt-6">
                        <Button type="button" variant="outline" onClick={prevStep} disabled={currentStep === 1}>
                            Back
                        </Button>

                        {currentStep < steps.length ? (
                            <Button type="button" onClick={nextStep}>
                                Next <ChevronsRight className="ml-2 h-4 w-4" />
                            </Button>
                        ) : (
                            <Button type="submit" disabled={loading}>
                                {loading ? "Hiring..." : "Hire Worker"}
                            </Button>
                        )}
                    </div>

                </form>
            </Form>
        </div>
    );
}
