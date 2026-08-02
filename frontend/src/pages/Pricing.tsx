import { Link } from "react-router-dom";
import { Check } from "lucide-react";

const plans = [
  { name: "Free", price: "$0", credits: "300 AI credits/mo", features: ["5 meetings/mo", "Basic summaries", "Email support"] },
  { name: "Pro", price: "$29", credits: "3,000 AI credits/mo", features: ["Unlimited meetings", "RAG chat", "Follow-up emails", "Priority support"], highlighted: true },
  { name: "Team", price: "$99", credits: "10,000 AI credits/mo", features: ["Everything in Pro", "Admin dashboard", "Shared folders", "SSO"] },
];

export default function Pricing() {
  return (
    <div className="min-h-screen bg-gray-950 px-6 py-20 text-gray-100">
      <div className="mx-auto max-w-5xl text-center">
        <h1 className="text-4xl font-bold">Simple, transparent pricing</h1>
        <p className="mt-3 text-gray-400">Choose a plan that scales with your meetings.</p>
      </div>

      <div className="mx-auto mt-14 grid max-w-5xl grid-cols-1 gap-6 sm:grid-cols-3">
        {plans.map((plan) => (
          <div key={plan.name} className={`card ${plan.highlighted ? "border-brand-500 ring-1 ring-brand-500" : ""}`}>
            <h3 className="text-lg font-semibold">{plan.name}</h3>
            <p className="mt-2 text-3xl font-bold">{plan.price}<span className="text-sm font-normal text-gray-500">/mo</span></p>
            <p className="mt-1 text-sm text-brand-400">{plan.credits}</p>
            <ul className="mt-6 space-y-2 text-left text-sm text-gray-300">
              {plan.features.map((f) => (
                <li key={f} className="flex items-center gap-2">
                  <Check className="h-4 w-4 text-emerald-400" /> {f}
                </li>
              ))}
            </ul>
            <Link to="/register" className={plan.highlighted ? "btn-primary mt-8 w-full" : "btn-secondary mt-8 w-full"}>
              Choose {plan.name}
            </Link>
          </div>
        ))}
      </div>
    </div>
  );
}
