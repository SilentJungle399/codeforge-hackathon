import { Icon } from "@/components/Icon";

export function ApplicationHeader({ email }: { email: string }) {
	return (
		<header className="topbar">
			<div className="topbar-brand">
				<span className="brand-mark small">
					<Icon name="leaf" size={19} />
				</span>
				<span>
					morrow<span className="brand-period">.</span>
				</span>
				<span className="topbar-divider" />
			</div>
			<div className="topbar-right">
				<span className="secure-label">
					<Icon name="shield" size={15} /> Your details are secure
				</span>
				<button className="profile-button" aria-label="Account">
					<span>{email ? email[0].toUpperCase() : "A"}</span>
				</button>
			</div>
		</header>
	);
}
