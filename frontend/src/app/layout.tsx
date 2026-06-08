import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Управление СПП",
  description: "Микросервис управления справочником элементов СПП",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="ru">
      <body>{children}</body>
    </html>
  );
}
