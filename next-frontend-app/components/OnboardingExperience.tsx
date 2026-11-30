"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { FormEvent } from "react";
import { useRouter } from "next/navigation";
import { Icon } from "@/components/Icon";
import { DynamicField } from "@/components/DynamicField";
import { AuthScreen } from "@/components/AuthScreen";
import { AssistantPanel } from "@/components/AssistantPanel";
import { ApplicationSidebar } from "@/components/ApplicationSidebar";
import { ApplicationHeader } from "@/components/ApplicationHeader";
import { API_BASE, MOCK_MODE, request } from "@/lib/contracts";
import type {
	ApplicationResponse,
	AuthResponse,
	ChatMessage,
	ConversationResponse,
	FormDefinition,
	FormField,
} from "@/lib/contracts";
import { demoForm } from "@/lib/mock-data";
import { validateFieldValue, validateFormDefinition } from "@/lib/form-validation.mjs";
import {
	addTurn,
	appendAssistantDelta,
	finishAssistantMessage,
	requireHumanAssistance,
	setFieldMessages,
	setFormValue,
} from "@/lib/chat-state.mjs";

type AuthMode = "login" | "register";
type ChatState = Record<string, ChatMessage[]>;
type SocketStatus = "idle" | "connecting" | "connected" | "disconnected" | "error";

type ExperienceProps = { view: "login" | "onboarding" };

function mockMessage(fieldId: string, text: string): string {
	if (/unknown|not sure|unavailable|human/i.test(text))
		return "I cannot answer this reliably from the available information. Please speak with a human representative for help with this question.";
	const fieldName: Record<string, string> = {
		policy_type:
			"This field asks which policy structure you want to consider. Individual cover is for one insured person, while a family floater represents a shared cover structure for the people listed. Check the details shown in your application before choosing.",
		sum_insured:
			"Sum Insured is the coverage amount shown for the policy. The available choices are listed in this form. I can explain the wording, but I can’t recommend an amount for your circumstances.",
		policy_period:
			"Policy period means the duration selected for this policy term. The exact options available to you are displayed in the form.",
		relationship_to_proposer:
			"This asks how each person covered is related to the proposer, the person making the application. Select the relationship that accurately describes the person.",
		occupation:
			"This field asks you to identify your occupation using the categories shown. Please choose the option that best matches your situation.",
		height_weight:
			"The form requests height and weight as part of the information it collects. Enter your own current measurements; I can’t interpret them medically.",
		pre_existing_conditions:
			"This field asks you to report medical conditions that existed before this application. Answer based on your own records and the form’s instructions; I can explain terms, but can’t advise what to declare.",
		previous_illnesses_treatments:
			"This asks about previous illnesses, injuries, or treatments. Include information requested by the form and use your records if you need to check details.",
		previous_health_insurance:
			"This asks whether you have had health insurance coverage before. Use the form’s follow-up questions to provide any additional details requested.",
	};
	return (
		fieldName[fieldId] ||
		"I can help explain the wording and choices shown for this field. What would you like to know?"
	);
}

export default function OnboardingExperience({ view }: ExperienceProps) {
	const router = useRouter();
	const [authMode, setAuthMode] = useState<AuthMode>("login");
	const [isAuthenticated, setIsAuthenticated] = useState(false);
	const [authLoading, setAuthLoading] = useState(false);
	const [authError, setAuthError] = useState("");
	const [email, setEmail] = useState("");
	const [password, setPassword] = useState("");
	const [fullName, setFullName] = useState("");
	const [token, setToken] = useState("");
	const [applicationId, setApplicationId] = useState("");
	const [completedStageIds, setCompletedStageIds] = useState<string[]>([]);
	const [form, setForm] = useState<FormDefinition | null>(null);
	const [loadError, setLoadError] = useState("");
	const [stepIndex, setStepIndex] = useState(0);
	const [values, setValues] = useState<Record<string, string>>({});
	const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});
	const [saved, setSaved] = useState(true);
	const [assistantField, setAssistantField] = useState<FormField | null>(null);
	const [chats, setChats] = useState<ChatState>({});
	const [draft, setDraft] = useState("");
	const [socketStatus, setSocketStatus] = useState<SocketStatus>("idle");
	const [socketError, setSocketError] = useState("");
	const [pending, setPending] = useState(false);
	const socketRef = useRef<WebSocket | null>(null);
	const bottomRef = useRef<HTMLDivElement>(null);
	const currentMessages = useMemo(
		() => (assistantField ? chats[assistantField.id] || [] : []),
		[assistantField, chats]
	);

	useEffect(() => () => socketRef.current?.close(), []);
	useEffect(() => {
		bottomRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
	}, [currentMessages]);

	const initApplication = useCallback(async (authToken: string) => {
		setLoadError("");
		if (MOCK_MODE) {
			const issues = validateFormDefinition(demoForm);
			if (issues.length) {
				setLoadError(`Demo form configuration is invalid: ${issues.join(" ")}`);
				return;
			}
			setApplicationId("demo-application");
			setForm(demoForm);
			setIsAuthenticated(true);
			return;
		}
		try {
			const accountKey = window.localStorage.getItem("onboarding_email") || "unknown";
			const applicationStorageKey = `onboarding_application_${accountKey.toLowerCase()}`;
			const storedApplicationId = window.localStorage.getItem(applicationStorageKey);
			let app: ApplicationResponse;
			try {
				app = await request<ApplicationResponse>(
					"/applications",
					{ method: "POST", body: JSON.stringify(storedApplicationId ? { application_id: storedApplicationId } : {}) },
					authToken
				);
			} catch (error) {
				if (!storedApplicationId || !(error instanceof Error) || !error.message.includes("not found")) throw error;
				window.localStorage.removeItem(applicationStorageKey);
				app = await request<ApplicationResponse>("/applications", { method: "POST", body: JSON.stringify({}) }, authToken);
			}
			setApplicationId(app.application_id);
			window.localStorage.setItem(applicationStorageKey, app.application_id);
			const savedApplication = await request<ApplicationResponse>(
				`/applications/${encodeURIComponent(app.application_id)}`,
				{},
				authToken
			);
			if (savedApplication.answers && typeof savedApplication.answers === "object")
				setValues(savedApplication.answers);
			const progress = savedApplication.progress as { completed_stage_ids?: string[] } | undefined;
			const completed = progress?.completed_stage_ids || [];
			setCompletedStageIds(completed);
			const config = await request<FormDefinition>(
				`/applications/${encodeURIComponent(app.application_id)}/form`,
				{},
				authToken
			);
			const issues = validateFormDefinition(config);
			if (issues.length) throw new Error(`Form configuration is invalid: ${issues.join(" ")}`);
			setForm(config);
			const savedStageIndex = config.stages.findIndex((item) => item.id === savedApplication.current_stage_id);
			setStepIndex(savedStageIndex >= 0 ? savedStageIndex : 0);
			setIsAuthenticated(true);
		} catch (error) {
			setLoadError(
				error instanceof Error ? error.message : "Unable to open your application."
			);
		}
	}, []);

	useEffect(() => {
		if (view !== "onboarding") return;
		if (MOCK_MODE) {
			void Promise.resolve().then(() => {
				setToken("mock-session");
				setEmail(window.localStorage.getItem("onboarding_email") || "");
				return initApplication("mock-session");
			});
			return;
		}
		const savedToken = window.localStorage.getItem("onboarding_access_token");
		if (!savedToken) {
			router.replace("/login");
			return;
		}
		void request<AuthResponse>("/auth/me", {}, savedToken)
			.then(() => {
				setToken(savedToken);
				setEmail(window.localStorage.getItem("onboarding_email") || "");
				return initApplication(savedToken);
			})
			.catch(() => {
				window.localStorage.removeItem("onboarding_access_token");
				router.replace("/login");
			});
	}, [initApplication, router, view]);

	const handleAuth = async (event: FormEvent<HTMLFormElement>) => {
		event.preventDefault();
		setAuthError("");
		setAuthLoading(true);
		try {
			if (MOCK_MODE) {
				window.localStorage.setItem("onboarding_access_token", "mock-session");
				window.localStorage.setItem("onboarding_email", email);
				router.push("/onboarding");
				return;
			}
			// These payloads follow contracts/http-api.md and the FastAPI request models.
			const path = authMode === "register" ? "/auth/register" : "/auth/login";
			const auth = await request<AuthResponse>(path, {
				method: "POST",
				body: JSON.stringify(
					authMode === "register"
						? { full_name: fullName, email, password }
						: { email, password }
				),
			});
			const receivedToken = auth.access_token || "";
			if (!receivedToken)
				throw new Error(
					"The authentication response did not include access_token. Update the frontend adapter when the backend schema is published."
				);
			setToken(receivedToken);
			window.localStorage.setItem("onboarding_access_token", receivedToken);
			window.localStorage.setItem("onboarding_email", email);
			router.push("/onboarding");
		} catch (error) {
			setAuthError(
				error instanceof Error ? error.message : "Unable to authenticate. Please try again."
			);
		} finally {
			setAuthLoading(false);
		}
	};

	const updateValue = (fieldId: string, value: string) => {
		setValues((current) => setFormValue(current, fieldId, value));
		setFieldErrors((current) => {
			const next = { ...current };
			delete next[fieldId];
			return next;
		});
		setSaved(false);
	};
	const saveAnswers = async (currentStageId?: string, completed = completedStageIds): Promise<boolean> => {
		if (!applicationId || !form) return false;
		try {
			if (!MOCK_MODE)
				await request(
					`/applications/${encodeURIComponent(applicationId)}/answers`,
					{ method: "PATCH", body: JSON.stringify({ answers: values, current_stage_id: currentStageId, completed_stage_ids: completed }) },
					token
				);
			setSaved(true);
			return true;
		} catch (error) {
			setLoadError(error instanceof Error ? error.message : "Could not save answers.");
			return false;
		}
	};
	const goToNextStep = async () => {
		if (!form || !stage) return;
		const errors: Record<string, string> = {};
		for (const field of form.fields.filter((item) => item.stage_id === stage.id)) {
			const error = validateFieldValue(field, values[field.id] || "");
			if (error) errors[field.id] = error;
		}
		setFieldErrors((current) => ({ ...current, ...errors }));
		if (Object.keys(errors).length) return;
		const nextStage = stages[stepIndex + 1];
		const completed = stage ? [...new Set([...completedStageIds, stage.id])] : completedStageIds;
		if (!(await saveAnswers(nextStage?.id || stage?.id, completed))) return;
		setCompletedStageIds(completed);
		if (nextStage) setStepIndex((current) => current + 1);
	};
	const navigateToStep = async (index: number) => {
		if (index === stepIndex || index < 0 || index >= stages.length) return;
		if (!(await saveAnswers(stages[index]?.id, completedStageIds))) return;
		setStepIndex(index);
	};

	const connectConversation = async (field: FormField) => {
		socketRef.current?.close();
		socketRef.current = null;
		setSocketError("");
		setSocketStatus("connecting");
		setPending(false);
		if (MOCK_MODE) {
			setSocketStatus("connected");
			return;
		}
		try {
			const conversation = await request<ConversationResponse>(
				`/applications/${encodeURIComponent(applicationId)}/fields/${encodeURIComponent(
					field.id
				)}/conversation`,
				{ method: "POST", body: JSON.stringify({}) },
				token
			);
			setChats((current) =>
				setFieldMessages(
					current,
					field.id,
					conversation.messages.map((message, i) => ({
						id: message.message_id || `${field.id}-${i}`,
						role: message.role,
						text: message.text || message.content || "",
						sources: message.sources,
					}))
				)
			);
			const wsBase = API_BASE
				? API_BASE.replace(/^http/, "ws")
				: window.location.origin.replace(/^http/, "ws");
			const ws = new WebSocket(`${wsBase}${conversation.websocket_path}`);
			socketRef.current = ws;
			ws.onopen = () =>
				ws.send(
					JSON.stringify({ type: "authenticate", ticket: conversation.connection_ticket })
				);
			ws.onmessage = (event) => {
				let message: {
					type: string;
					message_id?: string;
					conversation_id?: string;
					delta?: string;
					text?: string;
					code?: string;
					message?: string;
					sources?: ChatMessage["sources"];
				};
				try {
					message = JSON.parse(event.data);
				} catch {
					setSocketError("Received an unreadable response. Retry the connection.");
					setSocketStatus("error");
					return;
				}
				if (message.type === "ready") {
					setSocketStatus("connected");
					setSocketError("");
					return;
				}
				if (message.type === "assistant_token")
					setChats((current) =>
						setFieldMessages(
							current,
							field.id,
							appendAssistantDelta(
								current[field.id] || [],
								message.message_id || "",
								message.delta || ""
							)
						)
					);
				if (message.type === "assistant_complete") {
					setChats((current) =>
						setFieldMessages(
							current,
							field.id,
							finishAssistantMessage(
								current[field.id] || [],
								message.message_id || "",
								message.sources || []
							)
						)
					);
					setPending(false);
				}
				if (message.type === "assistant_needs_human") {
					setChats((current) =>
						setFieldMessages(
							current,
							field.id,
							requireHumanAssistance(
								current[field.id] || [],
								message.message_id || "",
								message.text ||
									"I cannot answer this reliably from the available information."
							)
						)
					);
					setPending(false);
				}
				if (message.type === "error") {
					setSocketError(message.message || message.code || "Assistant connection error");
					setSocketStatus("error");
					setPending(false);
				}
			};
			ws.onerror = () => {
				setSocketStatus("error");
				setSocketError(
					"Connection interrupted. Your typed message is still here; retry to continue."
				);
			};
			ws.onclose = () =>
				setSocketStatus((status) => (status === "error" ? status : "disconnected"));
		} catch (error) {
			setSocketStatus("error");
			setSocketError(
				error instanceof Error ? error.message : "Unable to open this conversation."
			);
		}
	};

	const openAssistant = (field: FormField) => {
		setAssistantField(field);
		setDraft("");
		void connectConversation(field);
	};

	const sendMessage = (event: FormEvent<HTMLFormElement>) => {
		event.preventDefault();
		const text = draft.trim();
		if (!text || !assistantField || pending) return;
		const messageId =
			typeof crypto !== "undefined" && crypto.randomUUID
				? crypto.randomUUID()
				: `msg-${Date.now()}`;
		setChats((current) =>
			setFieldMessages(
				current,
				assistantField.id,
				addTurn(current[assistantField.id] || [], messageId, text)
			)
		);
		setDraft("");
		setPending(true);
		if (MOCK_MODE) {
			const answer = mockMessage(assistantField.id, text);
			let cursor = 0;
			const timer = window.setInterval(() => {
				const delta = answer.slice(cursor, cursor + 8);
				cursor += 8;
				setChats((current) => {
					const updated: ChatMessage[] = appendAssistantDelta(
						current[assistantField.id] || [],
						messageId,
						delta
					);
					const withLimit: ChatMessage[] = updated.map((item: ChatMessage) =>
						item.id === messageId &&
						item.role === "assistant" &&
						/cannot answer this reliably/i.test(answer)
							? { ...item, needsHuman: true }
							: item
					);
					return setFieldMessages(current, assistantField.id, withLimit);
				});
				if (cursor >= answer.length) {
					window.clearInterval(timer);
					setPending(false);
				}
			}, 32);
			return;
		}
		const ws = socketRef.current;
		if (!ws || ws.readyState !== WebSocket.OPEN) {
			setPending(false);
			setSocketError(
				"You are disconnected. Your message is visible above. Retry before sending again."
			);
			return;
		}
		ws.send(JSON.stringify({ type: "user_message", message_id: messageId, text }));
	};

	const stages = form ? [...form.stages].sort((a, b) => a.order - b.order) : [];
	const stage = stages[stepIndex];
	const sections =
		stage && form
			? [...form.sections]
					.filter((section) => section.stage_id === stage.id)
					.sort((a, b) => a.order - b.order)
			: [];

	if (view === "login")
		return (
			<AuthScreen
				mode={authMode}
				setMode={(mode) => {
					setAuthMode(mode);
					setAuthError("");
				}}
				fullName={fullName}
				setFullName={setFullName}
				email={email}
				setEmail={setEmail}
				password={password}
				setPassword={setPassword}
				loading={authLoading}
				error={authError}
				onSubmit={handleAuth}
			/>
		);
	if (!isAuthenticated || !form)
		return (
			<main className="auth-page">
				<div className="loading-application" role={loadError ? "alert" : "status"}>
					<p>{loadError || "Opening your application…"}</p>
					{loadError && (
						<button
							className="primary-button"
							onClick={() => void initApplication(token)}
						>
							Retry
						</button>
					)}
				</div>
			</main>
		);

	return (
		<main className="app-shell">
			<ApplicationHeader email={email} />
			<div className="workspace">
				<ApplicationSidebar
					stages={stages}
					stepIndex={stepIndex}
					onStepChange={(index) => void navigateToStep(index)}
				/>
				<section className="form-area">
					<div className="form-content">
						<div className="breadcrumb">
							<span>Application</span>
							<span>/</span>
							<strong>{stage?.title}</strong>
						</div>
						<div className="step-heading">
							<div>
								<p className="eyebrow muted">
									STEP {String(stepIndex + 1).padStart(2, "0")}{" "}
									<span className="heading-slash">/</span>{" "}
									{String(stages.length).padStart(2, "0")}
								</p>
								<h1>{stage?.title}</h1>
								<p className="step-intro">
									A few details to help us understand what you’re looking for.
								</p>
							</div>
							<span className="step-illustration">
								<Icon name="sparkle" size={25} />
							</span>
						</div>
						{loadError && (
							<div className="inline-error form-error" role="alert">
								{loadError}
								<button onClick={() => setLoadError("")}>Dismiss</button>
							</div>
						)}
						<div className="section-stack">
							{sections.map((section) => (
								<section className="form-section" key={section.id}>
									<div className="section-heading">
										<span className="section-marker" />
										<div>
											<h2>{section.title}</h2>
											{section.description && <p>{section.description}</p>}
										</div>
									</div>
									<div className="field-grid">
										{form.fields
											.filter(
												(field) =>
													field.stage_id === stage?.id &&
													field.section_id === section.id
											)
											.map((field) => (
												<div className="field-row" key={field.id}>
													<div className="field-label-row">
														<label htmlFor={field.id}>
															{field.label}
															{field.required && (
																<span className="required-star">
																	*
																</span>
															)}
														</label>
														{field.assistance_enabled && (
															<button
																className="field-help"
																aria-label={`Get help with ${field.label}`}
																title={`Ask about ${field.label}`}
																onClick={() => openAssistant(field)}
															>
																<Icon name="help" size={18} />
																<span>Need help?</span>
															</button>
														)}
													</div>
													{field.description && (
														<p
															className="field-description"
															id={`${field.id}-description`}
														>
															{field.description}
														</p>
													)}
													<DynamicField
														field={field}
														value={values[field.id] || ""}
												error={fieldErrors[field.id]}
														onChange={(value) =>
															updateValue(field.id, value)
														}
													/>
											{fieldErrors[field.id] && (
												<p className="field-error" id={`${field.id}-error`} role="alert">{fieldErrors[field.id]}</p>
											)}
												</div>
											))}
									</div>
								</section>
							))}
						</div>
						<div className="form-footer">
							<div className="save-status">
								<span className={`save-dot ${saved ? "" : "unsaved"}`} />
								{saved ? "All changes saved" : "You have unsaved changes"}
							</div>
							<div className="footer-actions">
								<button
									className="text-button"
									disabled={stepIndex === 0}
									onClick={() => void navigateToStep(stepIndex - 1)}
								>
									<Icon name="back" size={17} /> Back
								</button>
								<button
									className="primary-button continue-button"
									onClick={() => {
										void goToNextStep();
									}}
								>
									{stepIndex === stages.length - 1
										? "Save and finish"
										: "Continue"}
									<Icon name="arrow" size={17} />
								</button>
							</div>
						</div>
					</div>
				</section>
			</div>
			<AssistantPanel
				assistantField={assistantField}
				setAssistantField={setAssistantField}
				socketRef={socketRef}
				setSocketStatus={setSocketStatus}
				socketStatus={socketStatus}
				socketError={socketError}
				currentMessages={currentMessages}
				pending={pending}
				draft={draft}
				setDraft={setDraft}
				connectConversation={connectConversation}
				sendMessage={sendMessage}
				bottomRef={bottomRef}
			/>
		</main>
	);
}
