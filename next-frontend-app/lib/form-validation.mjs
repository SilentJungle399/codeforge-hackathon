const REQUIRED_ASSISTED_FIELDS = [
  "policy_type",
  "sum_insured",
  "policy_period",
  "relationship_to_proposer",
  "occupation",
  "height_weight",
  "pre_existing_conditions",
  "previous_illnesses_treatments",
  "previous_health_insurance",
];

const INPUT_TYPES = new Set(["text", "textarea", "number", "select", "radio", "checkbox", "date", "composite"]);
const OPTION_TYPES = new Set(["select", "radio", "checkbox"]);

function isRecord(value) {
  return value !== null && typeof value === "object" && !Array.isArray(value);
}

function validateRules(rules, path, errors) {
  if (rules === undefined) return;
  if (!isRecord(rules)) {
    errors.push(`${path} must be an object.`);
    return;
  }
  for (const key of ["min", "max"]) {
    if (rules[key] !== undefined && (typeof rules[key] !== "number" || !Number.isFinite(rules[key]))) {
      errors.push(`${path}.${key} must be a finite number.`);
    }
  }
  for (const key of ["min_length", "max_length"]) {
    if (rules[key] !== undefined && (!Number.isInteger(rules[key]) || rules[key] < 0)) {
      errors.push(`${path}.${key} must be a non-negative integer.`);
    }
  }
  if (rules.min !== undefined && rules.max !== undefined && rules.min > rules.max) errors.push(`${path}.min must not exceed max.`);
  if (rules.min_length !== undefined && rules.max_length !== undefined && rules.min_length > rules.max_length) errors.push(`${path}.min_length must not exceed max_length.`);
  if (rules.pattern !== undefined) {
    if (typeof rules.pattern !== "string") errors.push(`${path}.pattern must be a string.`);
    else {
      try { new RegExp(rules.pattern); } catch { errors.push(`${path}.pattern is not a valid regular expression.`); }
    }
  }
  if (rules.placeholder !== undefined && typeof rules.placeholder !== "string") errors.push(`${path}.placeholder must be a string.`);
  if (rules.format !== undefined && !["email", "tel"].includes(rules.format)) errors.push(`${path}.format must be email or tel.`);
}

export function validateFormDefinition(form) {
  const errors = [];
  if (!isRecord(form)) return ["Form definition must be an object."];
  for (const key of ["form_id", "form_version", "product_type"]) {
    if (typeof form[key] !== "string" || !form[key].trim()) errors.push(`Form ${key} must be a non-empty string.`);
  }
  for (const key of ["stages", "sections", "fields"]) {
    if (!Array.isArray(form[key])) errors.push(`Form ${key} must be an array.`);
  }
  if (errors.length) return errors;

  const stages = new Map();
  for (const stage of form.stages) {
    if (!isRecord(stage) || typeof stage.id !== "string" || !stage.id || typeof stage.title !== "string" || !Number.isFinite(stage.order)) {
      errors.push("Every stage needs a unique id, title, and numeric order.");
      continue;
    }
    if (stages.has(stage.id)) errors.push(`Duplicate stage id: ${stage.id}.`);
    stages.set(stage.id, stage);
  }

  const sections = new Map();
  for (const section of form.sections) {
    if (!isRecord(section) || typeof section.id !== "string" || !section.id || typeof section.title !== "string" || !Number.isFinite(section.order)) {
      errors.push("Every section needs an id, title, and numeric order.");
      continue;
    }
    if (!stages.has(section.stage_id)) errors.push(`Section ${section.id} references unknown stage ${section.stage_id}.`);
    if (sections.has(section.id)) errors.push(`Duplicate section id: ${section.id}.`);
    sections.set(section.id, section);
  }

  const fields = new Map();
  for (const field of form.fields) {
    if (!isRecord(field) || typeof field.id !== "string" || !field.id) {
      errors.push("Every field needs a non-empty stable id.");
      continue;
    }
    const path = `Field ${field.id}`;
    if (fields.has(field.id)) errors.push(`Duplicate field id: ${field.id}.`);
    fields.set(field.id, field);
    for (const key of ["stage_id", "section_id", "label", "description"]) {
      if (typeof field[key] !== "string" || !field[key].trim()) errors.push(`${path}.${key} must be a non-empty string.`);
    }
    if (!stages.has(field.stage_id)) errors.push(`${path} references unknown stage ${field.stage_id}.`);
    const section = sections.get(field.section_id);
    if (!section) errors.push(`${path} references unknown section ${field.section_id}.`);
    else if (section.stage_id !== field.stage_id) errors.push(`${path} section ${field.section_id} belongs to a different stage.`);
    if (!INPUT_TYPES.has(field.input_type)) errors.push(`${path}.input_type is unsupported.`);
    if (!Array.isArray(field.options)) errors.push(`${path}.options must be an array.`);
    else {
      const optionValues = new Set();
      for (const option of field.options) {
        if (!isRecord(option) || typeof option.value !== "string" || !option.value || typeof option.label !== "string" || !option.label) {
          errors.push(`${path} has an invalid option.`);
          continue;
        }
        if (optionValues.has(option.value)) errors.push(`${path} has duplicate option value ${option.value}.`);
        optionValues.add(option.value);
      }
      if (OPTION_TYPES.has(field.input_type) && optionValues.size === 0) errors.push(`${path} needs at least one option.`);
      if (!OPTION_TYPES.has(field.input_type) && optionValues.size > 0) errors.push(`${path} cannot define options for ${field.input_type}.`);
    }
    if (typeof field.required !== "boolean") errors.push(`${path}.required must be explicitly true or false.`);
    if (typeof field.assistance_enabled !== "boolean") errors.push(`${path}.assistance_enabled must be explicitly true or false.`);
    if (field.help_topic !== undefined && field.help_topic !== field.id) errors.push(`${path}.help_topic must match its stable field id.`);
    validateRules(field.validation, `${path}.validation`, errors);
    if (field.input_type === "composite") {
      if (!Array.isArray(field.composite_fields) || field.composite_fields.length < 2) errors.push(`${path} needs at least two composite_fields.`);
      else {
        const childIds = new Set();
        for (const child of field.composite_fields) {
          if (!isRecord(child) || typeof child.id !== "string" || !child.id || typeof child.label !== "string" || !child.label || !["text", "number"].includes(child.input_type)) {
            errors.push(`${path} has an invalid composite field.`);
            continue;
          }
          if (childIds.has(child.id)) errors.push(`${path} has duplicate composite field id ${child.id}.`);
          childIds.add(child.id);
          validateRules(child.validation, `${path}.${child.id}.validation`, errors);
        }
      }
    } else if (field.composite_fields !== undefined) errors.push(`${path}.composite_fields is only valid for composite inputs.`);
  }

  for (const id of REQUIRED_ASSISTED_FIELDS) {
    const field = fields.get(id);
    if (!field) errors.push(`Required assistance field is missing: ${id}.`);
    else if (field.assistance_enabled !== true) errors.push(`Required assistance field ${id} must be assistance-enabled.`);
  }
  return errors;
}

export function validateFieldValue(field, value) {
  const rules = field.validation || {};
  const empty = value === undefined || value === null || value.trim() === "";
  if (field.input_type === "composite") {
    const values = String(value || "").split("|");
    for (let index = 0; index < (field.composite_fields || []).length; index += 1) {
      const child = field.composite_fields[index];
      const childValue = (values[index] || "").trim();
      if ((child.required ?? field.required) && !childValue) return `${child.label} is required.`;
      if (!childValue) continue;
      const childRules = child.validation || {};
      if (child.input_type === "number") {
        const number = Number(childValue);
        if (!Number.isFinite(number)) return `${child.label} must be a number.`;
        if (childRules.min !== undefined && number < childRules.min) return `${child.label} must be at least ${childRules.min}.`;
        if (childRules.max !== undefined && number > childRules.max) return `${child.label} must be no more than ${childRules.max}.`;
      }
    }
    return null;
  }
  if (empty) return field.required ? "This field is required." : null;
  if (field.input_type === "checkbox") {
    let selected;
    try { selected = JSON.parse(value); } catch { return "Select valid options."; }
    if (!Array.isArray(selected) || selected.some((item) => typeof item !== "string")) return "Select valid options.";
    if (field.required && selected.length === 0) return "Select at least one option.";
    const options = new Set((field.options || []).map((option) => option.value));
    if (selected.some((item) => !options.has(item))) return "Select a valid option.";
    return null;
  }
  if (field.input_type === "select" || field.input_type === "radio") {
    return (field.options || []).some((option) => option.value === value) ? null : "Select a valid option.";
  }
  if (field.input_type === "number") {
    const number = Number(value);
    if (!Number.isFinite(number)) return "Enter a valid number.";
    if (rules.min !== undefined && number < rules.min) return `Enter a value of at least ${rules.min}.`;
    if (rules.max !== undefined && number > rules.max) return `Enter a value no greater than ${rules.max}.`;
  }
  if (rules.min_length !== undefined && value.length < rules.min_length) return `Enter at least ${rules.min_length} characters.`;
  if (rules.max_length !== undefined && value.length > rules.max_length) return `Enter no more than ${rules.max_length} characters.`;
  if (rules.pattern !== undefined) {
    let pattern;
    try { pattern = new RegExp(rules.pattern); } catch { return "This field has an invalid validation rule."; }
    const match = pattern.exec(value);
    if (!match || match.index !== 0 || match[0].length !== value.length) return rules.format === "email" ? "Enter a valid email address." : rules.format === "tel" ? "Enter a valid phone number." : "Enter a value in the required format.";
  }
  return null;
}
