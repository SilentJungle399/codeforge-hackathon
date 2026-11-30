/** @typedef {{id:string, role:'user'|'assistant', text:string, sources?:Array<{source_id:string,title:string}>, needsHuman?:boolean}} ChatMessage */

export function addTurn(messages, messageId, text) {
  return [...messages, { id: messageId, role: "user", text }, { id: messageId, role: "assistant", text: "" }];
}

export function appendAssistantDelta(messages, messageId, delta) {
  return messages.map((message) => message.id === messageId && message.role === "assistant" ? { ...message, text: message.text + delta } : message);
}

export function finishAssistantMessage(messages, messageId, sources = []) {
  return messages.map((message) => message.id === messageId && message.role === "assistant" ? { ...message, sources } : message);
}

export function requireHumanAssistance(messages, messageId, text) {
  return messages.map((message) => message.id === messageId && message.role === "assistant" ? { ...message, text, needsHuman: true } : message);
}

export function setFieldMessages(chats, fieldId, messages) {
  return { ...chats, [fieldId]: messages };
}

export function setFormValue(values, fieldId, value) {
  return { ...values, [fieldId]: value };
}
