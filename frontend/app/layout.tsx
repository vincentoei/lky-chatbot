import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "A question for the LKY persona",
  description: "Explore an interpretation of Lee Kuan Yew’s voice and inspect the historical evidence behind an answer.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}
