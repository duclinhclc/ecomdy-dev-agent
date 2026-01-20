import { Bot, LineChart, MessageSquare, Zap } from "lucide-react"

const features = [
    {
        name: "AI Workers",
        description: "Hire specialized agents for Ad Management, Content Creation, and Customer Support.",
        icon: Bot,
    },
    {
        name: "Chat Interface",
        description: "Talk to your data naturally. Ask 'How are my ads performing?' and get instant answers.",
        icon: MessageSquare,
    },
    {
        name: "Instant Connectors",
        description: "One-click integration with TikTok, Shopify, Facebook Ads, and Google Analytics.",
        icon: Zap,
    },
    {
        name: "Smart Insights",
        description: "Proactive recommendations to scale budgets or kill underperforming campaigns.",
        icon: LineChart,
    },
]

export function Features() {
    return (
        <section id="features" className="py-24 bg-slate-50 dark:bg-slate-900/50">
            <div className="container">
                <div className="mx-auto max-w-2xl text-center">
                    <h2 className="text-3xl font-bold tracking-tight sm:text-4xl bg-clip-text text-transparent bg-gradient-to-b from-slate-900 to-slate-600 dark:from-white dark:to-slate-400">
                        Everything you need to scale
                    </h2>
                    <p className="mt-6 text-lg leading-8 text-muted-foreground">
                        Replace your fragmented tool stack with a single AI operating system.
                    </p>
                </div>
                <div className="mx-auto mt-16 max-w-2xl sm:mt-20 lg:mt-24 lg:max-w-none">
                    <dl className="grid max-w-xl grid-cols-1 gap-x-8 gap-y-16 lg:max-w-none lg:grid-cols-4">
                        {features.map((feature) => (
                            <div key={feature.name} className="flex flex-col relative group">
                                <div className="mb-6 flex h-14 w-14 items-center justify-center rounded-2xl bg-blue-500/10 text-blue-600 group-hover:bg-blue-600 group-hover:text-white transition-colors duration-300">
                                    <feature.icon className="h-7 w-7" aria-hidden="true" />
                                </div>
                                <dt className="text-xl font-semibold leading-7 text-foreground">
                                    {feature.name}
                                </dt>
                                <dd className="mt-3 flex flex-auto flex-col text-base leading-7 text-muted-foreground">
                                    <p className="flex-auto">{feature.description}</p>
                                </dd>
                            </div>
                        ))}
                    </dl>
                </div>
            </div>
        </section>
    )
}
