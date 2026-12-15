import type { ButtonHTMLAttributes, ReactNode } from "react";
import { AlertCircle, Inbox, LoaderCircle } from "lucide-react";

type ButtonVariant = "primary" | "secondary" | "ghost";
const buttonStyles: Record<ButtonVariant, string> = {
	primary: "bg-[#047857] text-white hover:bg-[#065f46] disabled:bg-slate-400",
	secondary:
		"border border-slate-300 bg-white text-slate-ink hover:bg-slate-50 disabled:text-slate-400",
	ghost: "text-slate-700 hover:bg-slate-100 disabled:text-slate-400",
};

export function Button({
	variant = "primary",
	className = "",
	type = "button",
	...props
}: ButtonHTMLAttributes<HTMLButtonElement> & { variant?: ButtonVariant }) {
	return (
		<button
			type={type}
			className={`inline-flex min-h-11 items-center justify-center gap-2 rounded-xl px-5 py-2.5 text-sm font-semibold transition-colors disabled:cursor-not-allowed ${buttonStyles[variant]} ${className}`}
			{...props}
		/>
	);
}

export function Card({
	children,
	className = "",
	...props
}: {
	children: ReactNode;
	className?: string;
	"aria-label"?: string;
}) {
	return (
		<section
			className={`rounded-2xl border border-slate-200/80 bg-white p-5 shadow-[0_12px_40px_-24px_rgba(15,23,42,.25)] sm:p-7 ${className}`}
			{...props}
		>
			{children}
		</section>
	);
}

export function PageContainer({
	eyebrow,
	title,
	description,
	children,
}: {
	eyebrow: string;
	title: string;
	description: string;
	children: ReactNode;
}) {
	return (
		<div className="mx-auto w-full max-w-6xl px-5 py-10 sm:px-8 sm:py-16">
			<p className="eyebrow">{eyebrow}</p>
			<h1 className="mt-3 max-w-3xl text-4xl font-bold tracking-tight text-slate-ink sm:text-5xl">
				{title}
			</h1>
			<p className="mt-5 max-w-2xl text-base leading-7 text-slate-600 sm:text-lg">
				{description}
			</p>
			<div className="mt-9">{children}</div>
		</div>
	);
}

type StatusTone = "ready" | "warning" | "unavailable" | "synthetic";
const statusStyles: Record<StatusTone, string> = {
	ready: "bg-emerald-50 text-emerald-800 ring-emerald-200",
	warning: "bg-amber-50 text-amber-900 ring-amber-200",
	unavailable: "bg-slate-100 text-slate-700 ring-slate-200",
	synthetic: "bg-teal-50 text-teal-900 ring-teal-200",
};
export function StatusIndicator({
	tone,
	children,
}: {
	tone: StatusTone;
	children: ReactNode;
}) {
	return (
		<span
			className={`inline-flex items-center gap-2 rounded-full px-3 py-1 text-xs font-bold ring-1 ring-inset ${statusStyles[tone]}`}
		>
			<span aria-hidden="true" className="size-1.5 rounded-full bg-current" />
			{children}
		</span>
	);
}

export function LoadingState({ label = "Loading…" }: { label?: string }) {
	return (
		<div
			role="status"
			className="flex items-center gap-3 rounded-xl border border-slate-200 bg-white p-5 text-slate-700"
		>
			<LoaderCircle
				className="size-5 animate-spin motion-reduce:animate-none"
				aria-hidden="true"
			/>
			{label}
		</div>
	);
}

export function EmptyState({
	title,
	description,
}: {
	title: string;
	description: string;
}) {
	return (
		<Card>
			<Inbox className="size-6 text-teal-700" aria-hidden="true" />
			<h2 className="mt-4 text-lg font-semibold">{title}</h2>
			<p className="mt-2 text-sm leading-6 text-slate-600">{description}</p>
		</Card>
	);
}

export function ErrorState({
	title = "Something went wrong",
	description,
	onRetry,
}: {
	title?: string;
	description: string;
	onRetry?: () => void;
}) {
	return (
		<div
			role="alert"
			className="rounded-2xl border border-amber-300 bg-amber-50 p-5 text-amber-950"
		>
			<AlertCircle aria-hidden="true" className="size-6" />
			<h2 className="mt-3 text-lg font-semibold">{title}</h2>
			<p className="mt-2 text-sm">{description}</p>
			{onRetry && (
				<Button variant="secondary" className="mt-4" onClick={onRetry}>
					Try again
				</Button>
			)}
		</div>
	);
}
