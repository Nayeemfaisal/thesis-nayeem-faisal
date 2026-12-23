import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "RUL-Prognose für Lithium-Ionen-Batterien – Thesis von Nayeem Faisal",
  description: "Erkunden Sie Nayeem Faisals laufende Batterieforschung in Litauen und lesen Sie die aktuelle, noch nicht eingereichte THA-Arbeitsfassung.",
  openGraph: { title: "Laufende RUL-Forschung für Lithium-Ionen-Batterien – Nayeem Faisal", description: "Aktuellen Forschungsstand in Litauen erkunden und die noch nicht eingereichte THA-Arbeitsfassung lesen.", url: "/thesis", images: ["/og.png"] },
  twitter: { card: "summary_large_image", title: "Laufende RUL-Forschung für Lithium-Ionen-Batterien – Nayeem Faisal", description: "Aktuellen Forschungsstand in Litauen erkunden und die noch nicht eingereichte THA-Arbeitsfassung lesen.", images: ["/og.png"] },
};

export default function ThesisLayout({ children }: { children: React.ReactNode }) { return children; }
