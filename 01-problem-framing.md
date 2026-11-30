# Stage 1: Problem Framing

## 1. Domain and scope

**Domain:** Health insurance onboarding  
**Primary focus:** Helping customers understand the questions and information requested while completing a health insurance application.

For this challenge, our team is focusing on the customer onboarding journey for an individual purchasing health insurance. The journey considered includes:

1. Customer registration and entry of personal details.
2. Health insurance product selection.
3. Discussion and selection of coverage requirements.
4. Supporting document upload.
5. Completion of the health-related risk questionnaire.
6. Review and underwriting by the insurer.
7. Communication of the outcome and, where accepted, progression towards policy issuance.

## 2. Candidate problems

### Candidate problem 1 — Lack of contextual guidance during onboarding

**Problem:** Customers may find it difficult to understand health insurance terminology, coverage-related questions, and individual form fields while completing an application. Explanations may not be available at the point where a customer has a doubt.

-   **Who is affected:** Customers applying for health insurance, particularly those unfamiliar with insurance terminology or application requirements.
-   **Why it may matter:** A customer who misunderstands a question may provide an inaccurate answer, pause the application, leave the form incomplete, or seek assistance from customer support.
-   **Potential response:** Provide a contextual conversational assistant that customers can open from an individual form field to ask questions and receive an explanation relevant to that field.

### Candidate problem 2 — Manual cross-document data verification

**Problem:** Information entered by a customer in the application form may differ from information contained in the documents they submit. Identifying discrepancies across form fields and multiple documents can add to the manual work involved in underwriting.

-   **Who is affected:** Underwriting employees and other staff responsible for reviewing application information and supporting documents.
-   **Why it may matter:** Reviewers may need to spend additional time comparing information across different sources and identifying inconsistencies.
-   **Potential response:** Use AI-assisted document processing to extract relevant information and highlight possible discrepancies between uploaded documents and information entered in the application. The output would support review rather than independently determine the underwriting outcome.

### Candidate problem 3 — Lack of consolidated customer context during human assistance

**Problem:** When a customer requires assistance from a company employee, that employee may need to review the customer's onboarding progress, submitted information, and previous interactions to understand the situation.

-   **Who is affected:** Customer support employees and customers who require human assistance during onboarding.
-   **Why it may matter:** Reviewing the case may take additional time, and customers may need to repeat information they have already provided.
-   **Potential response:** Generate a summary of the customer's onboarding progress and relevant interactions for the support employee when the case is handed over to a human.

## 3. Selected problem and rationale

**Selected candidate:** Candidate problem 1 — Lack of contextual guidance during onboarding.

### Problem statement

Customers completing health insurance applications may struggle to understand unfamiliar insurance terminology, coverage-related questions, and individual form fields. When they cannot easily get an explanation in the context of the question they are answering, they may misunderstand the information being requested, provide inaccurate or incomplete answers, or need assistance outside the application.

### Affected users

-   People applying for health insurance.
-   First-time applicants or customers with limited familiarity with health insurance terminology.
-   Customers who need clarification while selecting a product, defining coverage requirements, uploading documents, or completing health-related declarations.

### Why this problem was selected - Rationale

Our team selected this problem for the following reasons:

1. **Direct customer impact:** It addresses a difficulty experienced by customers themselves while completing an application, rather than focusing primarily on an internal insurer process.
2. **Assistance at the point of confusion:** The proposed assistant is available beside the form field where the question arises. Customers do not need to leave the application or search separately for an explanation.
3. **Relevant across the onboarding journey:** Questions can arise during product selection, coverage selection, document requirements, and risk declarations. Contextual assistance can support customers at these different points.
4. **Appropriate use of conversational AI:** Customers may have follow-up questions or describe what they do not understand in their own words. A conversational interface can respond to those questions rather than relying only on fixed descriptions or static tooltips.
5. **Focused and demonstrable scope:** The team can build a focused prototype around a health insurance application form and a field-level assistant, then demonstrate how the assistant helps a customer understand selected fields.

### Intended outcome

The intended outcome is for customers to understand the field they are completing and resolve related questions without leaving the application. The assistant should explain the meaning of a field and clarify relevant options, while the customer remains responsible for choosing and confirming their answers.

## 4. Problems not selected

### Candidate problem 2 — Manual cross-document data verification

**Reason for parking:** This problem primarily targets internal underwriting efficiency rather than customer understanding during application completion. It also requires document extraction, matching information across different sources, and distinguishing genuine discrepancies from differences that may be acceptable. This would introduce a separate document-processing and validation workload for the prototype.

### Candidate problem 3 — Lack of consolidated customer context during human assistance

**Reason for parking:** This problem focuses on helping customer support employees review cases after a customer needs human assistance. Although it may improve support efficiency, it addresses a later operational handoff rather than helping customers understand the form while they are completing it.

## 5. Assumptions and hypotheses

The following are working assumptions and hypotheses:

-   Some customers may find health insurance terminology and application questions difficult to understand.
-   Customers may need explanations that are specific to the form field they are completing.
-   Contextual explanations may help customers provide more accurate and complete answers.
