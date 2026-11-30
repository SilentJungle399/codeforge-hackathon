import type { ReactNode } from "react";
export function Icon({ name, size = 18 }: { name: string; size?: number }) {
	const common = {
		width: size,
		height: size,
		viewBox: "0 0 24 24",
		fill: "none",
		stroke: "currentColor",
		strokeWidth: 1.8,
		strokeLinecap: "round" as const,
		strokeLinejoin: "round" as const,
		"aria-hidden": true as const,
	};
	const paths: Record<string, ReactNode> = {
		leaf: (
			<>
				<path d="M20 4c-7 0-13 2-13 9a6 6 0 0 0 6 6c7 0 9-8 7-15Z" />
				<path d="M4 21c2-5 6-9 12-12" />
			</>
		),
		check: <path d="m5 12 4 4L19 6" />,
		arrow: <path d="M5 12h14m-6-6 6 6-6 6" />,
		back: <path d="m15 18-6-6 6-6" />,
		close: <path d="m18 6-12 12M6 6l12 12" />,
		help: (
			<>
				<circle cx="12" cy="12" r="9" />
				<path d="M9.6 9a2.5 2.5 0 1 1 4.2 1.8c-1.1 1-1.8 1.4-1.8 3" />
				<path d="M12 17h.01" />
			</>
		),
		send: (
			<>
				<path d="m22 2-7 20-4-9-9-4 20-7Z" />
				<path d="M22 2 11 13" />
			</>
		),
		shield: (
			<>
				<path d="M12 22s8-4 8-11V5l-8-3-8 3v6c0 7 8 11 8 11Z" />
				<path d="m9 12 2 2 4-4" />
			</>
		),
		sparkle: (
			<>
				<path d="m12 3 1.9 5.8L20 11l-6.1 2.2L12 19l-2-5.8L4 11l6-2.2L12 3Z" />
				<path d="m19 14 1.1 2.9L23 18l-2.9 1.1L19 22l-1.1-2.9L15 18l2.9-1.1L19 14Z" />
			</>
		),
		message: (
			<>
				<path d="M21 11.5a8.4 8.4 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.4 8.4 0 0 1-3.8-.9L3 21l1.9-5.7a8.4 8.4 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.4 8.4 0 0 1 3.8-.9h.5a8.5 8.5 0 0 1 8 8v.5Z" />
			</>
		),
		lock: (
			<>
				<rect x="4" y="10" width="16" height="11" rx="2" />
				<path d="M8 10V7a4 4 0 0 1 8 0v3" />
			</>
		),
	};
	return <svg {...common}>{paths[name] ?? paths.sparkle}</svg>;
}


