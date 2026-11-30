"use client";

import type { FormEvent, RefObject, Dispatch, SetStateAction } from "react";
import { Icon } from "@/components/Icon";
import type { ChatMessage, FormField } from "@/lib/contracts";

type SocketStatus = "idle" | "connecting" | "connected" | "disconnected" | "error";
type Props = {
	assistantField: FormField | null;
	setAssistantField: (field: FormField | null) => void;
	socketRef: RefObject<WebSocket | null>;
	setSocketStatus: Dispatch<SetStateAction<SocketStatus>>;
	socketStatus: SocketStatus;
	socketError: string;
	currentMessages: ChatMessage[];
	pending: boolean;
	draft: string;
	setDraft: (draft: string) => void;
	connectConversation: (field: FormField) => void;
	sendMessage: (event: FormEvent<HTMLFormElement>) => void;
	bottomRef: RefObject<HTMLDivElement | null>;
};

export function AssistantPanel(props: Props) {
	const { assistantField, setAssistantField, socketRef, setSocketStatus, socketStatus, socketError, currentMessages, pending, draft, setDraft, connectConversation, sendMessage, bottomRef } = props;
	if (!assistantField) return null;
	return (<>
					<button
						className="panel-scrim"
						aria-label="Close assistant"
						onClick={() => {
							socketRef.current?.close();
							setAssistantField(null);
							setSocketStatus("idle");
						}}
					/>
					<aside className="assistant-panel" aria-label="Field assistant">
						<div className="assistant-head">
							<div className="assistant-avatar">
								<Icon name="sparkle" size={19} />
							</div>
							<div className="assistant-title">
								<h2>A little help</h2>
								<span>
									<i
										className={
											socketStatus === "connected"
												? "online-dot"
												: "offline-dot"
										}
									/>
									{socketStatus === "connecting"
										? "Connecting…"
										: socketStatus === "connected"
										? "Here with you"
										: socketStatus === "error"
										? "Connection issue"
										: "Disconnected"}
								</span>
							</div>
							<button
								className="panel-close"
								aria-label="Close assistant"
								onClick={() => {
									socketRef.current?.close();
									setAssistantField(null);
									setSocketStatus("idle");
								}}
							>
								<Icon name="close" size={18} />
							</button>
						</div>
						<div className="assistant-context">
							<span className="context-label">ABOUT THIS FIELD</span>
							<strong>{assistantField.label}</strong>
							<span>
								{assistantField.description ||
									"Ask us anything about this question."}
							</span>
						</div>
						<div className="chat-body">
							{currentMessages.length === 0 && (
								<div className="chat-empty">
									<div className="empty-orbit">
										<Icon name="sparkle" size={23} />
									</div>
									<h3>What would you like to know?</h3>
									<p>
										Ask about this field or the options you see. I’ll help
										clarify the wording.
									</p>
									<button onClick={() => setDraft("What does this field mean?")}>
										What does this field mean? <Icon name="arrow" size={14} />
									</button>
									<button
										onClick={() =>
											setDraft("I have a question you may not know")
										}
									>
										What if information isn’t available?{" "}
										<Icon name="arrow" size={14} />
									</button>
								</div>
							)}
							{currentMessages.map((message, index) => (
								<div
									className={`message-row ${message.role}`}
									key={`${message.id}-${index}`}
								>
									<div className={`message-avatar ${message.role}`}>
										{message.role === "assistant" ? (
											<Icon name="sparkle" size={14} />
										) : (
											"Y"
										)}
									</div>
									<div className="message-content">
										<div className={`message-bubble ${message.role}`}>
											{message.text ||
												(pending && index === currentMessages.length - 1 ? (
													<span className="typing-dots">
														<i />
														<i />
														<i />
													</span>
												) : (
													""
												))}
										</div>
										{message.sources?.length ? (
											<div className="sources">
												<span>Sources</span>
												{message.sources.map((source) => (
													<span
														className="source-chip"
														key={source.source_id}
													>
														{source.title}
													</span>
												))}
											</div>
										) : null}
										{message.needsHuman && (
											<div className="human-help">
												<div>
													<strong>Would you like more help?</strong>
													<span>
														A person from our team can help with this
														question.
													</span>
												</div>
												<button type="button" className="human-button">
													Talk to a person <Icon name="arrow" size={14} />
												</button>
												<small>
													This demo button does not open a support
													request.
												</small>
											</div>
										)}
									</div>
								</div>
							))}
							<div ref={bottomRef} />
						</div>
						{(socketStatus === "error" || socketStatus === "disconnected") && (
							<div className="connection-warning" role="status">
								<span>
									{socketError || "The connection closed. Retry to continue."}
								</span>
								<button onClick={() => void connectConversation(assistantField)}>
									Retry connection
								</button>
							</div>
						)}
						<form className="chat-composer" onSubmit={sendMessage}>
							<textarea
								aria-label="Message"
								rows={2}
								placeholder="Ask a question…"
								value={draft}
								onChange={(e) => setDraft(e.target.value)}
								onKeyDown={(e) => {
									if (e.key === "Enter" && !e.shiftKey) {
										e.preventDefault();
										e.currentTarget.form?.requestSubmit();
									}
								}}
							/>
							<div className="composer-bottom">
								<span>
									<Icon name="shield" size={13} /> Answers are for guidance
								</span>
								<button
									aria-label="Send message"
									type="submit"
									disabled={
										!draft.trim() || pending || socketStatus !== "connected"
									}
								>
									<Icon name="send" size={16} />
								</button>
							</div>
						</form>
					</aside>
				</>	);
}
