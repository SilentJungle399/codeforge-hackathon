import type { FormField } from "./contracts";
export function validateFormDefinition(form: unknown): string[];
export function validateFieldValue(field: FormField, value: string): string | null;
