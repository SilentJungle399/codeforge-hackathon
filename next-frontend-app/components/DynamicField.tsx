import type { ChangeEvent } from "react";
import type { FormField } from "@/lib/contracts";
export function DynamicField({
	field,
	value,
	onChange,
	error,
}: {
	field: FormField;
	value: string;
	onChange: (value: string) => void;
	error?: string;
}) {
	const common = {
		id: field.id,
		value,
		onChange: (e: ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) =>
			onChange(e.target.value),
		"aria-invalid": Boolean(error),
		"aria-describedby": [field.description && `${field.id}-description`, error && `${field.id}-error`]
			.filter(Boolean)
			.join(" ") || undefined,
	};
	if (field.input_type === "textarea")
		return (
			<textarea
				{...common}
				rows={4}
				required={field.required}
				placeholder={field.validation?.placeholder || "Type your answer"}
				minLength={field.validation?.min_length}
				maxLength={field.validation?.max_length}
				className={`form-control textarea-control ${error ? "invalid" : ""}`}
			/>
		);
	if (field.input_type === "select")
		return (
			<select {...common} required={field.required} className={`form-control ${error ? "invalid" : ""}`}>
				<option value="">Select an option</option>
				{field.options.map((option) => (
					<option value={option.value} key={option.value}>
						{option.label}
					</option>
				))}
			</select>
		);
	if (field.input_type === "radio" || field.input_type === "checkbox") {
		let selectedValues: string[] = [];
		if (field.input_type === "checkbox" && value) {
			try {
				selectedValues = JSON.parse(value) as string[];
			} catch {
				selectedValues = [];
			}
		}
		return (
			<div className="choice-list">
				{field.options.map((option) => {
					const checked =
						field.input_type === "checkbox"
							? selectedValues.includes(option.value)
							: value === option.value;
					return (
						<label
							className={`choice-card ${checked ? "selected" : ""}`}
							key={option.value}
							style={{ width: "100%" }}
						>
							<input
								type={field.input_type}
								name={field.id}
								value={option.value}
								checked={checked}
								aria-invalid={Boolean(error)}
								aria-describedby={error ? `${field.id}-error` : undefined}
								required={field.required && field.input_type === "radio"}
								onChange={() =>
									onChange(
										field.input_type === "checkbox"
											? JSON.stringify(
													checked
														? selectedValues.filter(
																(item) => item !== option.value
														  )
														: [...selectedValues, option.value]
											  )
											: option.value
									)
								}
							/>
							<span className="choice-dot" />
							<span>{option.label}</span>
						</label>
					);
				})}
			</div>
		);
	}
	if (field.input_type === "composite")
		return (
			<div className="composite-grid">
				{(field.composite_fields || []).map((part, index) => {
					const values = value.split("|");
					return (
						<label className="composite-input" key={part.id}>
							<input
								aria-label={part.label}
								type={part.input_type}
								min={part.validation?.min}
								max={part.validation?.max}
								minLength={part.validation?.min_length}
								maxLength={part.validation?.max_length}
								placeholder={part.placeholder || part.validation?.placeholder}
								value={values[index] || ""}
								required={part.required ?? field.required}
								aria-invalid={Boolean(error)}
								aria-describedby={error ? `${field.id}-error` : undefined}
								onChange={(event) => {
									values[index] = event.target.value;
									onChange(values.join("|"));
								}}
							/>
							{part.id === "height_cm" ? <span>cm</span> : part.id === "weight_kg" ? <span>kg</span> : null}
						</label>
					);
				})}
			</div>
		);
	const inputType = field.validation?.format || (field.input_type === "number" || field.input_type === "date" ? field.input_type : "text");
	return (
		<input
			{...common}
			type={inputType}
			min={field.validation?.min}
			max={field.validation?.max}
			minLength={field.validation?.min_length}
			maxLength={field.validation?.max_length}
			pattern={field.validation?.pattern}
			required={field.required}
			placeholder={
				field.validation?.placeholder ||
				(field.input_type === "text" ? "Enter your answer" : undefined)
			}
			className={`form-control ${error ? "invalid" : ""}`}
		/>
	);
}
