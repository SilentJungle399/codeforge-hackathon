export type InputOption = { value: string; label: string };
export type FieldValidation = {
  min?: number;
  max?: number;
  min_length?: number;
  max_length?: number;
  pattern?: string;
  format?: "email" | "tel";
  placeholder?: string;
};
export type CompositeField = {
  id: string;
  label: string;
  input_type: "text" | "number";
  placeholder?: string;
  required?: boolean;
  validation?: FieldValidation;
};
export type FormField = {
  id: string; stage_id: string; section_id: string; label: string; description: string;
  input_type: "text" | "textarea" | "number" | "select" | "radio" | "checkbox" | "date" | "composite";
  options: InputOption[]; required: boolean; assistance_enabled: boolean; help_topic?: string;
  validation?: FieldValidation;
  composite_fields?: CompositeField[];
};
export type FormStage = { id: string; title: string; order: number };
export type FormSection = { id: string; stage_id: string; title: string; description?: string; order: number };
export type FormDefinition = { form_id: string; form_version: string; product_type: string; stages: FormStage[]; sections: FormSection[]; fields: FormField[] };
export type Source = { source_id: string; title: string };
export type ChatMessage = { id: string; role: "user" | "assistant"; text: string; sources?: Source[]; needsHuman?: boolean };
export type ConversationResponse = { conversation_id: string; field_id: string; websocket_path: string; connection_ticket: string; messages: Array<{ message_id?: string; role: "user" | "assistant"; text?: string; content?: string; sources?: Source[] }> };
export type ApplicationResponse = { application_id: string; status?: string; answers?: Record<string, string>; [key: string]: unknown };
export type AuthResponse = { access_token?: string; token_type?: string; customer?: { id?: string; name?: string; email?: string }; [key: string]: unknown };

// Integrated mode is the default. Mocks are an explicit opt-in for isolated UI demos.
export const API_BASE = (process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000").replace(/\/$/, "");
export const MOCK_MODE = process.env.NEXT_PUBLIC_USE_MOCKS === "true";
export const apiUrl = (path: string) => `${API_BASE}/api/v1${path}`;

export async function request<T>(path: string, options: RequestInit = {}, token?: string): Promise<T> {
  const response = await fetch(apiUrl(path), {
    ...options,
    headers: { "Content-Type": "application/json", ...(token ? { Authorization: `Bearer ${token}` } : {}), ...options.headers },
    cache: "no-store",
  });
  const body = await response.json().catch(() => ({}));
  if (!response.ok) {
    const error = body?.error;
    throw new Error(error?.message || `Request failed (${response.status})`);
  }
  return body as T;
}

