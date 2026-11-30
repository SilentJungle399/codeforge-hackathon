import type { ChangeEvent } from "react";
import type { FormField } from "@/lib/contracts";
export function DynamicField({
	field,
	value,
	onChange,
}: {
	field: FormField;
	value: string;
	onChange: (value: string) => void;
}) {
	const common = {
		id: field.id,
		value,
		onChange: (e: ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) =>
			onChange(e.target.value),
		required: field.required,
		"aria-describedby": `${field.id}-description`,
	};
	if (field.input_type === "textarea")
		return (
			<textarea
				{...common}
				rows={4}
				placeholder={field.validation?.placeholder || "Type your answer"}
				className="form-control textarea-control"
			/>
		);
	if (field.input_type === "select")
		return (
			<select {...common} className="form-control">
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
						>
							<input
								type={field.input_type}
								name={field.id}
								value={option.value}
								checked={checked}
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
				<label className="composite-input">
					<input
						aria-label="Height"
						type="number"
						min="1"
						placeholder="Height"
						value={value.split("|")[0] || ""}
						onChange={(e) => onChange(`${e.target.value}|${value.split("|")[1] || ""}`)}
					/>
					<span>cm</span>
				</label>
				<label className="composite-input">
					<input
						aria-label="Weight"
						type="number"
						min="1"
						placeholder="Weight"
						value={value.split("|")[1] || ""}
						onChange={(e) => onChange(`${value.split("|")[0] || ""}|${e.target.value}`)}
					/>
					<span>kg</span>
				</label>
			</div>
		);
	return (
		<input
			{...common}
			type={
				field.input_type === "number" || field.input_type === "date"
					? field.input_type
					: "text"
			}
			min={field.validation?.min}
			max={field.validation?.max}
			placeholder={
				field.validation?.placeholder ||
				(field.input_type === "text" ? "Enter your answer" : undefined)
			}
			className="form-control"
		/>
	);
}


