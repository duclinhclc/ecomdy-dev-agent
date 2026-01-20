
"use client";

import { useState, useEffect, useRef } from "react";
import { Send, Plus, Search, MoreVertical, MessageSquare } from "lucide-react";
import { format } from "date-fns";

import api from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Card } from "@/components/ui/card";

type Message = {
    id?: number;
    sender_type: 'user' | 'ai_worker';
    content: string;
    created_at?: string;
};

type Conversation = {
    id: number;
    title: string;
    worker_id: number;
    updated_at: string;
};

type Worker = {
    id: number;
    name: string;
    role: string;
};

export default function ChatPage() {
    const [conversations, setConversations] = useState<Conversation[]>([]);
    const [workers, setWorkers] = useState<Worker[]>([]);
    const [selectedConv, setSelectedConv] = useState<Conversation | null>(null);
    const [messages, setMessages] = useState<Message[]>([]);
    const [input, setInput] = useState("");
    const [isConnected, setIsConnected] = useState(false);

    const ws = useRef<WebSocket | null>(null);
    const scrollRef = useRef<HTMLDivElement>(null);

    // Fetch initial data
    useEffect(() => {
        const initData = async () => {
            // 1. Get Workers to allow creating new chats
            const workersRes = await api.get("/workers/");
            setWorkers(workersRes.data);

            // 2. Get existing conversations
            const convRes = await api.get("/chat/conversations");
            setConversations(convRes.data);
        };
        initData();
    }, []);

    // Connect WebSocket when conversation selected
    useEffect(() => {
        if (!selectedConv) return;

        // Reset messages (In real app, fetch history first)
        setMessages([]);

        // Close existing
        if (ws.current) ws.current.close();

        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//localhost:8000/api/v1/chat/ws/${selectedConv.id}`;

        ws.current = new WebSocket(wsUrl);

        ws.current.onopen = () => {
            console.log("WS Connected");
            setIsConnected(true);
        };

        ws.current.onmessage = (event) => {
            const text = event.data;
            // Simple handling: if message doesn't start with "[AI Name]", it's system or us
            // But for now, we trust the backend to only echo AI responses or we push our own locally

            // Backend echoes "Received". We might want to parse this better.
            // For MVP: Treat incoming text as AI message
            const newMessage: Message = {
                sender_type: 'ai_worker',
                content: text,
                created_at: new Date().toISOString()
            };
            setMessages((prev) => [...prev, newMessage]);
        };

        ws.current.onclose = () => setIsConnected(false);

        return () => {
            if (ws.current) ws.current.close();
        };

    }, [selectedConv]);

    // Auto-scroll
    useEffect(() => {
        if (scrollRef.current) {
            scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
        }
    }, [messages]);

    const sendMessage = () => {
        if (!input.trim() || !ws.current || !isConnected) return;

        // Optimistic UI update
        const userMsg: Message = {
            sender_type: 'user',
            content: input,
            created_at: new Date().toISOString()
        };
        setMessages((prev) => [...prev, userMsg]);

        // Send
        ws.current.send(input);
        setInput("");
    };

    const startNewChat = async (workerId: number) => {
        try {
            const worker = workers.find(w => w.id === workerId);
            const res = await api.post("/chat/conversations", {
                worker_id: workerId,
                title: `Chat with ${worker?.name || 'Worker'}`
            });
            setConversations([res.data, ...conversations]);
            setSelectedConv(res.data);
        } catch (err) {
            console.error(err);
        }
    };

    return (
        <div className="flex h-[calc(100vh-6rem)] bg-white border rounded-xl overflow-hidden shadow-sm">
            {/* Sidebar */}
            <div className="w-80 border-r bg-gray-50 flex flex-col">
                <div className="p-4 border-b space-y-4">
                    <div className="flex justify-between items-center">
                        <h2 className="font-semibold text-lg">Messages</h2>
                        <Button size="icon" variant="ghost">
                            <Plus className="h-5 w-5" />
                        </Button>
                    </div>
                    <div className="relative">
                        <Search className="absolute left-2 top-2.5 h-4 w-4 text-muted-foreground" />
                        <Input placeholder="Search..." className="pl-8 bg-white" />
                    </div>
                </div>

                <ScrollArea className="flex-1">
                    <div className="p-2 space-y-2">
                        {/* New Chat Section (Quick Access) */}
                        <div className="px-2 py-2">
                            <p className="text-xs font-semibold text-gray-400 mb-2 uppercase">New Chat</p>
                            <div className="flex gap-2 overflow-x-auto pb-2">
                                {workers.map(w => (
                                    <div key={w.id} className="flex flex-col items-center cursor-pointer min-w-[60px]" onClick={() => startNewChat(w.id)}>
                                        <Avatar className="h-10 w-10 border-2 border-white shadow-sm">
                                            <AvatarFallback className="bg-blue-100 text-blue-700">{w.name[0]}</AvatarFallback>
                                        </Avatar>
                                        <span className="text-[10px] mt-1 text-gray-600 truncate w-full text-center">{w.name}</span>
                                    </div>
                                ))}
                            </div>
                        </div>

                        <div className="px-2 py-2">
                            <p className="text-xs font-semibold text-gray-400 mb-2 uppercase">Recent</p>
                            {conversations.map((conv) => (
                                <div
                                    key={conv.id}
                                    onClick={() => setSelectedConv(conv)}
                                    className={`p-3 rounded-lg flex items-center gap-3 cursor-pointer transition-colors ${selectedConv?.id === conv.id ? 'bg-blue-100' : 'hover:bg-gray-100'
                                        }`}
                                >
                                    <Avatar>
                                        <AvatarFallback>AI</AvatarFallback>
                                    </Avatar>
                                    <div className="flex-1 overflow-hidden">
                                        <div className="flex justify-between items-baseline">
                                            <span className="font-medium truncate">{conv.title}</span>
                                            {/* <span className="text-xs text-gray-400">2m</span> */}
                                        </div>
                                        <p className="text-xs text-muted-foreground truncate">
                                            Click to continue chatting...
                                        </p>
                                    </div>
                                </div>
                            ))}
                        </div>
                    </div>
                </ScrollArea>
            </div>

            {/* Main Chat Area */}
            <div className="flex-1 flex flex-col bg-white">
                {selectedConv ? (
                    <>
                        {/* Header */}
                        <div className="h-16 border-b flex items-center justify-between px-6">
                            <div className="flex items-center gap-3">
                                <Avatar className="h-10 w-10">
                                    <AvatarFallback className="bg-indigo-100 text-indigo-700">AI</AvatarFallback>
                                </Avatar>
                                <div>
                                    <h3 className="font-semibold">{selectedConv.title}</h3>
                                    <div className="flex items-center gap-1.5">
                                        <span className={`h-2 w-2 rounded-full ${isConnected ? 'bg-green-500' : 'bg-red-500'}`}></span>
                                        <span className="text-xs text-muted-foreground">{isConnected ? 'Active' : 'Disconnected'}</span>
                                    </div>
                                </div>
                            </div>
                            <Button size="icon" variant="ghost">
                                <MoreVertical className="h-5 w-5 text-gray-500" />
                            </Button>
                        </div>

                        {/* Messages */}
                        <div className="flex-1 overflow-y-auto p-6 space-y-6 bg-slate-50/50" ref={scrollRef}>
                            {messages.map((msg, idx) => {
                                const isUser = msg.sender_type === 'user';
                                return (
                                    <div key={idx} className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
                                        <div className={`flex gap-3 max-w-[80%] ${isUser ? 'flex-row-reverse' : ''}`}>
                                            {!isUser && (
                                                <Avatar className="h-8 w-8 mt-1">
                                                    <AvatarFallback className="bg-indigo-100 text-indigo-700 text-xs">AI</AvatarFallback>
                                                </Avatar>
                                            )}

                                            <div className={`p-4 rounded-2xl shadow-sm text-sm whitespace-pre-wrap ${isUser
                                                ? 'bg-blue-600 text-white rounded-br-none'
                                                : 'bg-white text-gray-800 border border-gray-100 rounded-bl-none'
                                                }`}>
                                                {msg.content}
                                            </div>
                                        </div>
                                    </div>
                                );
                            })}
                        </div>

                        {/* Input */}
                        <div className="p-4 border-t bg-white">
                            <div className="flex gap-2">
                                <Button size="icon" variant="outline" className="shrink-0">
                                    <Plus className="h-5 w-5 text-gray-500" />
                                </Button>
                                <Input
                                    placeholder="Type your message..."
                                    className="flex-1"
                                    value={input}
                                    onChange={(e) => setInput(e.target.value)}
                                    onKeyDown={(e) => e.key === 'Enter' && sendMessage()}
                                />
                                <Button onClick={sendMessage} disabled={!isConnected || !input.trim()}>
                                    <Send className="h-4 w-4" />
                                </Button>
                            </div>
                        </div>
                    </>
                ) : (
                    <div className="flex-1 flex flex-col items-center justify-center text-center p-8">
                        <div className="h-20 w-20 rounded-full bg-blue-50 flex items-center justify-center mb-6">
                            <MessageSquare className="h-10 w-10 text-blue-500" />
                        </div>
                        <h3 className="text-xl font-semibold text-gray-900">Select a Conversation</h3>
                        <p className="text-muted-foreground max-w-sm mt-2">
                            Choose an existing chat from the sidebar or start a new conversation with one of your AI workers.
                        </p>
                    </div>
                )}
            </div>
        </div>
    );
}
