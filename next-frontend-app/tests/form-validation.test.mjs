import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import ts from "typescript";
import { validateFieldValue, validateFormDefinition } from "../lib/form-validation.mjs";

async function loadDemoForm() {
	const source = await readFile(new URL("../lib/mock-data.ts", import.meta.url), "utf8");
	const compiled = ts.transpileModule(source, {
		compilerOptions: { module: ts.ModuleKind.ESNext, target: ts.ScriptTarget.ES2022 },
	}).outputText;
	const fixtureModule = await import(`data:text/javascript;base64,${Buffer.from(compiled).toString("base64")}`);
	return fixtureModule.demoForm;
}

test("mock form satisfies the shared form contract and all nine assisted field IDs", async () => {
	assert.deepEqual(validateFormDefinition(await loadDemoForm()), []);
});

test("form definition validation reports broken section references and invalid patterns", async () => {
	const form = structuredClone(await loadDemoForm());
	form.fields.find((field) => field.id === "proposer_email").validation.pattern = "[";
	form.fields.find((field) => field.id === "policy_type").section_id = "missing_section";
	const errors = validateFormDefinition(form);
	assert.ok(errors.some((error) => error.includes("not a valid regular expression")));
	assert.ok(errors.some((error) => error.includes("unknown section missing_section")));
});

test("field validation enforces required, length, pattern, option, and numeric constraints", () => {
	assert.equal(validateFieldValue({ id: "name", input_type: "text", required: true }, "  "), "This field is required.");
	assert.equal(validateFieldValue({ id: "name", input_type: "text", required: true, validation: { min_length: 2 } }, "A"), "Enter at least 2 characters.");
	assert.equal(validateFieldValue({ id: "email", input_type: "text", required: true, validation: { pattern: "^[^@]+@[^@]+\\.[^@]+$", format: "email" } }, "not-an-email"), "Enter a valid email address.");
	assert.equal(validateFieldValue({ id: "mobile", input_type: "text", required: true, validation: { pattern: "^[0-9]{10}$", format: "tel" } }, "1234567890\n"), "Enter a valid phone number.");
	assert.equal(validateFieldValue({ id: "plan", input_type: "select", required: true, options: [{ value: "a", label: "A" }] }, "b"), "Select a valid option.");
	assert.equal(validateFieldValue({ id: "age", input_type: "number", required: true, validation: { min: 18, max: 120 } }, "17"), "Enter a value of at least 18.");
	assert.equal(validateFieldValue({ id: "consent", input_type: "checkbox", required: true, options: [{ value: "yes", label: "Yes" }] }, "[]"), "Select at least one option.");
});

test("composite height and weight checks use their child constraints", async () => {
	const form = await loadDemoForm();
	const field = form.fields.find((item) => item.id === "height_weight");
	assert.equal(validateFieldValue(field, "|68"), "Height (cm) is required.");
	assert.equal(validateFieldValue(field, "20|68"), "Height (cm) must be at least 50.");
	assert.equal(validateFieldValue(field, "170|68"), null);
});
