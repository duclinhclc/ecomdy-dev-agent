import Link from "next/link"
import { Button } from "@/components/ui/button"
import { ArrowRight, Bot, Sparkles } from "lucide-react"

export function Hero() {
    return (
        <section className="relative overflow-hidden pt-24 pb-32 md:pt-32 md:pb-48">
            {/* Background gradients */}
            <div className="absolute top-0 left-1/2 -z-10 h-[600px] w-full -translate-x-1/2 bg-[radial-gradient(ellipse_at_top,rgba(120,119,198,0.15),transparent_70%)]" />
            <div className="absolute top-0 right-0 -z-10 h-[600px] w-[600px] bg-blue-500/10 blur-[100px] rounded-full opacity-50 mix-blend-multiply" />
            <div className="absolute bottom-0 left-0 -z-10 h-[600px] w-[600px] bg-purple-500/10 blur-[100px] rounded-full opacity-50 mix-blend-multiply" />

            <div className="container flex flex-col items-center text-center">
                <div className="inline-flex items-center rounded-full border border-blue-500/20 bg-blue-500/10 px-3 py-1 text-sm font-medium text-blue-600 mb-8 backdrop-blur-sm">
                    <Sparkles className="mr-2 h-4 w-4" />
                    <span>New: AI Chat Interface Live</span>
                </div>

                <h1 className="max-w-4xl text-5xl font-bold tracking-tight md:text-7xl lg:text-8xl bg-clip-text text-transparent bg-gradient-to-b from-slate-900 to-slate-600 dark:from-white dark:to-slate-400 pb-2">
                    Your First AI <br />
                    <span className="bg-gradient-to-r from-blue-600 to-violet-600 bg-clip-text text-transparent">eCommerce Team</span>
                </h1>

                <p className="mt-8 max-w-2xl text-lg text-muted-foreground md:text-xl leading-relaxed">
                    Hire AI workers to analyze ads, optimize budgets, and chat with your data 24/7.
                    Stop wasting hours on spreadsheets. Let Ecomdy handle the operations.
                </p>

                <div className="mt-10 flex flex-col sm:flex-row gap-4 items-center w-full sm:w-auto">
                    <Link href="/signup" className="w-full sm:w-auto">
                        <Button size="lg" className="w-full h-14 px-8 text-lg rounded-full bg-gradient-to-r from-blue-600 to-violet-600 hover:opacity-90 transition-all shadow-lg hover:shadow-blue-500/25">
                            Start Free Trial <ArrowRight className="ml-2 h-5 w-5" />
                        </Button>
                    </Link>
                    <Link href="/demo" className="w-full sm:w-auto">
                        <Button variant="outline" size="lg" className="w-full h-14 px-8 text-lg rounded-full border-slate-200 hover:bg-slate-50 dark:border-slate-800 dark:hover:bg-slate-900">
                            View Interactive Demo
                        </Button>
                    </Link>
                </div>

                {/* Hero Image / Mockup */}
                <div className="mt-20 relative w-full max-w-5xl mx-auto group">
                    <div className="absolute -inset-1 bg-gradient-to-r from-blue-600 to-violet-600 rounded-2xl blur opacity-20 group-hover:opacity-40 transition duration-1000 group-hover:duration-200"></div>
                    <div className="relative rounded-2xl bg-slate-900 border border-slate-800 shadow-2xl overflow-hidden aspect-[16/9] flex items-center justify-center">
                        {/* Placeholder for verifyable mockup - replacing with a text for now if image not generated yet */}
                        <div className="text-center">
                            <Bot className="h-24 w-24 text-slate-700 mx-auto mb-4" />
                            <p className="text-slate-500 font-medium">Dashboard Preview</p>
                            <p className="text-xs text-slate-600">(AI Worker Interface)</p>
                        </div>
                    </div>
                </div>
            </div>
        </section>
    )
}
