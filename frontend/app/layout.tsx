import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "LKY persona · Controlled baseline",
  description: "An interpretation of Lee Kuan Yew’s voice. A prompt-only baseline, without verified historical evidence.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}
