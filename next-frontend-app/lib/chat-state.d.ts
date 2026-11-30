import type { ChatMessage } from "./contracts";
export function addTurn(messages: ChatMessage[], messageId: string, text: string): ChatMessage[];
export function appendAssistantDelta(messages: ChatMessage[], messageId: string, delta: string): ChatMessage[];
export function finishAssistantMessage(messages: ChatMessage[], messageId: string, sources?: NonNullable<ChatMessage["sources"]>): ChatMessage[];
export function requireHumanAssistance(messages: ChatMessage[], messageId: string, text: string): ChatMessage[];
export function setFieldMessages(chats: Record<string, ChatMessage[]>, fieldId: string, messages: ChatMessage[]): Record<string, ChatMessage[]>;
export function setFormValue(values: Record<string, string>, fieldId: string, value: string): Record<string, string>;
