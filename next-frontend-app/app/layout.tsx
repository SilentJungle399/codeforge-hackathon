import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Morrow — Health cover, made more human",
  description: "A thoughtful health insurance onboarding experience with clear, contextual help.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className="h-full antialiased">
      <body className="min-h-screen flex flex-col bg-[#f7faf8] text-[#18352e] antialiased">{children}</body>
    </html>
  );
}
