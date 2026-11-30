import type { FormStage } from "@/lib/contracts";
import { Icon } from "@/components/Icon";

type Props = {
	stages: FormStage[];
	stepIndex: number;
	onStepChange: (index: number) => void;
};

export function ApplicationSidebar({ stages, stepIndex, onStepChange }: Props) {
	const progress = Math.round(((stepIndex + 1) / Math.max(stages.length, 1)) * 100);
	return (
		<aside className="sidebar">
			<div className="sidebar-kicker">YOUR APPLICATION</div>
			<div className="progress-count"><strong>{String(progress).padStart(2, "0")}%</strong><span>complete</span></div>
			<div className="progress-track"><div style={{ width: `${progress}%` }} /></div>
			<nav className="stage-nav" aria-label="Application steps">
				{stages.map((stage, index) => (
					<button className={`stage-nav-item ${index === stepIndex ? "current" : ""} ${index < stepIndex ? "done" : ""}`} key={stage.id} onClick={() => onStepChange(index)}>
						<span className="stage-number">{index < stepIndex ? <Icon name="check" size={14} /> : String(index + 1).padStart(2, "0")}</span>
						<span>{stage.title}</span>
						{index === stepIndex && <span className="stage-current-dot" />}
					</button>
				))}
			</nav>
			<div className="sidebar-help"><div className="help-icon"><Icon name="message" size={17} /></div><p>Questions along the way?</p><span>Tap the <b>?</b> beside a field to get a little clarity.</span></div>
			<div className="sidebar-foot"><Icon name="shield" size={15} /> Your information is encrypted</div>
		</aside>
	);
}
