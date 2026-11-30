"use client";

import type { FormEvent } from "react";
import { Icon } from "@/components/Icon";
import { MOCK_MODE } from "@/lib/contracts";

type AuthMode = "login" | "register";

type Props = {
	mode: AuthMode;
	setMode: (mode: AuthMode) => void;
	fullName: string;
	setFullName: (value: string) => void;
	email: string;
	setEmail: (value: string) => void;
	password: string;
	setPassword: (value: string) => void;
	loading: boolean;
	error: string;
	onSubmit: (event: FormEvent<HTMLFormElement>) => void;
};

export function AuthScreen({
	mode,
	setMode,
	fullName,
	setFullName,
	email,
	setEmail,
	password,
	setPassword,
	loading,
	error,
	onSubmit,
}: Props) {
	return (
		<main className="auth-page">
			<div className="auth-brand">
				<span className="brand-mark">
					<Icon name="leaf" size={23} />
				</span>
				<span>
					morrow<span className="brand-period">.</span>
				</span>
			</div>
			<div className="auth-shell">
				<section className="auth-copy">
					<div className="eyebrow">
						<span className="eyebrow-dot" /> A little more clarity, at every step
					</div>
					<h1>
						Health cover,
						<br />
						<em>made more human.</em>
					</h1>
					<p>
						A simple, thoughtful way to explore health insurance. Take your time. We’ll
						be right here when you need us.
					</p>
					<div className="auth-assurance">
						<span>
							<Icon name="shield" size={16} />
						</span>{" "}
						Your information is private and secure
					</div>
					<div className="auth-art">
						<div className="art-orbit orbit-one" />
						<div className="art-orbit orbit-two" />
						<div className="art-orbit orbit-three" />
						<div className="art-core">
							<Icon name="leaf" size={48} />
						</div>
						<span className="art-star star-one">✳</span>
						<span className="art-star star-two">✦</span>
					</div>
				</section>
				<section className="auth-card">
					<div className="auth-card-top">
						<p className="eyebrow muted">YOUR COVER JOURNEY</p>
						<h2>{mode === "login" ? "Welcome back" : "Let’s get started"}</h2>
						<p>
							{mode === "login"
								? "Sign in to continue where you left off."
								: "Create an account to begin your application."}
						</p>
					</div>
					<div className="auth-tabs">
						<button
							className={mode === "login" ? "active" : ""}
							onClick={() => setMode("login")}
						>
							Sign in
						</button>
						<button
							className={mode === "register" ? "active" : ""}
							onClick={() => setMode("register")}
						>
							Create account
						</button>
					</div>
					<form className="auth-form" onSubmit={onSubmit}>
						{mode === "register" && (
							<label>
								Full name
								<input
									autoComplete="name"
									value={fullName}
									onChange={(event) => setFullName(event.target.value)}
									placeholder="How should we address you?"
									required
								/>
							</label>
						)}
						<label>
							Email address
							<input
								type="email"
								autoComplete="email"
								value={email}
								onChange={(event) => setEmail(event.target.value)}
								placeholder="you@example.com"
								required
							/>
						</label>
						<label>
							Password
							<input
								type="password"
								autoComplete={
									mode === "login" ? "current-password" : "new-password"
								}
								value={password}
								onChange={(event) => setPassword(event.target.value)}
								placeholder="At least 8 characters"
								minLength={8}
								required
							/>
						</label>
						{error && (
							<p className="inline-error" role="alert">
								{error}
							</p>
						)}
						<button
							type="submit"
							className="primary-button auth-submit"
							disabled={loading}
						>
							{loading
								? "Please wait…"
								: mode === "login"
								? "Sign in to your account"
								: "Create my account"}
							<Icon name="arrow" size={17} />
						</button>
					</form>
					<div className="auth-bottom">
						<Icon name="lock" size={14} /> Protected with care <span>·</span> Your
						details stay yours
					</div>
					{MOCK_MODE && <div className="demo-note"><span className="demo-dot" /> Interactive demo · synthetic example data</div>}
				</section>
			</div>
		</main>
	);
}
