import type { FormDefinition } from "./contracts";

// Synthetic UI fixture only. In API mode the authoritative definition comes from FastAPI.
export const demoForm: FormDefinition = {
  form_id: "health-insurance-onboarding", form_version: "1", product_type: "health_insurance",
  stages: [
    { id: "personal_details", title: "Personal details", order: 1 },
    { id: "product_selection", title: "Product selection", order: 2 },
    { id: "coverage_requirements", title: "Coverage", order: 3 },
    { id: "document_upload", title: "Documents", order: 4 },
    { id: "risk_questionnaire", title: "Health history", order: 5 },
  ],
  sections: [
    { id: "about_you", stage_id: "personal_details", title: "About you", description: "A few details to start your application.", order: 1 },
    { id: "cover", stage_id: "product_selection", title: "Choose your cover", description: "Select the structure that fits your household.", order: 1 },
    { id: "insured_people", stage_id: "coverage_requirements", title: "People and cover", order: 1 },
    { id: "documents", stage_id: "document_upload", title: "Documents", order: 1 },
    { id: "health", stage_id: "risk_questionnaire", title: "Health history", description: "Please answer accurately. You remain in control of every response.", order: 1 },
  ],
  fields: [
    { id: "full_name", stage_id: "personal_details", section_id: "about_you", label: "Full name", description: "Enter your name as it appears on your identity document.", input_type: "text", options: [], required: true, assistance_enabled: false },
    { id: "date_of_birth", stage_id: "personal_details", section_id: "about_you", label: "Date of birth", description: "", input_type: "date", options: [], required: true, assistance_enabled: false },
    { id: "email", stage_id: "personal_details", section_id: "about_you", label: "Email address", description: "", input_type: "text", options: [], required: true, assistance_enabled: false },
    { id: "policy_type", stage_id: "product_selection", section_id: "cover", label: "Policy type", description: "Select the policy structure you would like to explore.", input_type: "radio", options: [{ value: "individual", label: "Individual" }, { value: "family_floater", label: "Family Floater" }], required: true, assistance_enabled: true, help_topic: "policy_type" },
    { id: "sum_insured", stage_id: "coverage_requirements", section_id: "insured_people", label: "Sum Insured", description: "Choose a coverage amount from the available options.", input_type: "select", options: [{ value: "500000", label: "₹5 lakh" }, { value: "1000000", label: "₹10 lakh" }, { value: "2000000", label: "₹20 lakh" }], required: true, assistance_enabled: true, help_topic: "sum_insured" },
    { id: "policy_period", stage_id: "coverage_requirements", section_id: "insured_people", label: "Policy period", description: "Select the duration you want to consider.", input_type: "select", options: [{ value: "1", label: "1 year" }, { value: "2", label: "2 years" }, { value: "3", label: "3 years" }], required: true, assistance_enabled: true, help_topic: "policy_period" },
    { id: "relationship_to_proposer", stage_id: "coverage_requirements", section_id: "insured_people", label: "Relationship with proposer", description: "Tell us how each insured person is related to the proposer.", input_type: "select", options: [{ value: "self", label: "Self" }, { value: "spouse", label: "Spouse" }, { value: "child", label: "Child" }, { value: "parent", label: "Parent" }], required: true, assistance_enabled: true, help_topic: "relationship_to_proposer" },
    { id: "occupation", stage_id: "coverage_requirements", section_id: "insured_people", label: "Occupation", description: "Select the occupation category that best describes you.", input_type: "select", options: [{ value: "salaried", label: "Salaried" }, { value: "self_employed", label: "Self-employed" }, { value: "student", label: "Student" }, { value: "other", label: "Other" }], required: true, assistance_enabled: true, help_topic: "occupation" },
    { id: "height_weight", stage_id: "risk_questionnaire", section_id: "health", label: "Height and weight", description: "Enter your current measurements.", input_type: "composite", options: [], required: true, assistance_enabled: true, help_topic: "height_weight" },
    { id: "pre_existing_conditions", stage_id: "risk_questionnaire", section_id: "health", label: "Pre-existing diseases / medical conditions", description: "Please include any conditions you have been diagnosed with.", input_type: "textarea", options: [], required: true, assistance_enabled: true, help_topic: "pre_existing_conditions" },
    { id: "previous_illnesses_treatments", stage_id: "risk_questionnaire", section_id: "health", label: "Previous illnesses, injuries or treatments", description: "Share relevant history requested by the form.", input_type: "textarea", options: [], required: true, assistance_enabled: true, help_topic: "previous_illnesses_treatments" },
    { id: "previous_health_insurance", stage_id: "risk_questionnaire", section_id: "health", label: "Previous health insurance", description: "Tell us whether you have held health insurance before.", input_type: "radio", options: [{ value: "yes", label: "Yes" }, { value: "no", label: "No" }], required: true, assistance_enabled: true, help_topic: "previous_health_insurance" },
  ],
};

