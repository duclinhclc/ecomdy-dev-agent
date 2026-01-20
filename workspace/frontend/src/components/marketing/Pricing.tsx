import { Button } from "@/components/ui/button"
import { Check } from "lucide-react"
import Link from "next/link"

const tiers = [
    {
        name: "Starter",
        id: "tier-starter",
        href: "/signup",
        priceMonthly: "$99",
        description: "Perfect for solopreneurs and new stores.",
        features: [
            "1 AI Worker",
            "Connect TikTok Ads",
            "Basic Chat Interface",
            "Email Support",
        ],
        highlighted: false,
    },
    {
        name: "Professional",
        id: "tier-pro",
        href: "/signup",
        priceMonthly: "$299",
        description: "For growing brands scaling ad spend.",
        features: [
            "5 AI Workers",
            "All Connectors (Meta, Google, Shopify)",
            "Priority Intelligence Engine",
            "Advanced Analytics",
            "24/7 Priority Support",
        ],
        highlighted: true,
    },
    {
        name: "Enterprise",
        id: "tier-enterprise",
        href: "/contact",
        priceMonthly: "Custom",
        description: "For agencies and high-volume teams.",
        features: [
            "Unlimited AI Workers",
            "Custom Integrations",
            "Dedicated Account Manager",
            "SLA Agreements",
            "On-premise Deployment Options",
        ],
        highlighted: false,
    },
]

export function Pricing() {
    return (
        <section id="pricing" className="py-24 sm:py-32">
            <div className="container">
                <div className="mx-auto max-w-2xl text-center lg:max-w-4xl">
                    <h2 className="text-base font-semibold leading-7 text-blue-600">Pricing</h2>
                    <p className="mt-2 text-4xl font-bold tracking-tight text-foreground sm:text-5xl">
                        Simple pricing, huge ROI
                    </p>
                    <p className="mt-6 text-lg leading-8 text-muted-foreground">
                        Hire an entire AI team for less than the cost of one intern.
                    </p>
                </div>
                <div className="mx-auto mt-16 grid max-w-lg grid-cols-1 items-center gap-y-6 sm:mt-20 sm:gap-y-0 lg:max-w-4xl lg:grid-cols-3">
                    {tiers.map((tier, tierIdx) => (
                        <div
                            key={tier.id}
                            className={`
                relative flex flex-col justify-between rounded-3xl p-8 ring-1 ring-gray-200 dark:ring-gray-800 xl:p-10
                ${tier.highlighted
                                    ? 'bg-white dark:bg-slate-900 shadow-2xl scale-105 z-10 border-2 border-blue-600'
                                    : 'bg-white/50 dark:bg-slate-950/50 lg:mx-0'}
                ${tierIdx === 0 ? 'lg:rounded-r-none' : ''}
                ${tierIdx === 2 ? 'lg:rounded-l-none' : ''}
              `}
                        >
                            <div>
                                <div className="flex items-center justify-between gap-x-4">
                                    <h3
                                        id={tier.id}
                                        className={`text-lg font-semibold leading-8 ${tier.highlighted ? 'text-blue-600' : 'text-foreground'}`}
                                    >
                                        {tier.name}
                                    </h3>
                                    {tier.highlighted && (
                                        <span className="rounded-full bg-blue-600/10 px-2.5 py-1 text-xs font-semibold leading-5 text-blue-600">
                                            Most popular
                                        </span>
                                    )}
                                </div>
                                <p className="mt-4 text-sm leading-6 text-muted-foreground">{tier.description}</p>
                                <div className="mt-6 flex items-baseline gap-x-1">
                                    <span className="text-4xl font-bold tracking-tight text-foreground">{tier.priceMonthly}</span>
                                    <span className="text-sm font-semibold leading-6 text-muted-foreground">/month</span>
                                </div>
                                <ul role="list" className="mt-8 space-y-3 text-sm leading-6 text-muted-foreground">
                                    {tier.features.map((feature) => (
                                        <li key={feature} className="flex gap-x-3">
                                            <Check className="h-6 w-5 flex-none text-blue-600" aria-hidden="true" />
                                            {feature}
                                        </li>
                                    ))}
                                </ul>
                            </div>
                            <Link href={tier.href} className={`mt-8 block rounded-md px-3 py-2 text-center text-sm font-semibold leading-6 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600 ${tier.highlighted
                                    ? 'bg-blue-600 text-white shadow-sm hover:bg-blue-500'
                                    : 'bg-blue-50 text-blue-600 hover:bg-blue-100 ring-1 ring-inset ring-blue-200 dark:bg-white/10 dark:text-white'
                                }`}>
                                {tier.name === 'Enterprise' ? 'Contact sales' : 'Get started'}
                            </Link>
                        </div>
                    ))}
                </div>
            </div>
        </section>
    )
}
