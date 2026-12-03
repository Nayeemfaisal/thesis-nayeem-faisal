"use client";

import { useEffect, useState } from "react";

const languages = [
  { code: "de", label: "Deutsch" },
  { code: "en", label: "English" },
  { code: "fr", label: "Français" },
  { code: "es", label: "Español" },
  { code: "it", label: "Italiano" },
  { code: "tr", label: "Türkçe" },
  { code: "ar", label: "العربية" },
  { code: "bn", label: "বাংলা" },
  { code: "hi", label: "हिन्दी" },
  { code: "pl", label: "Polski" },
  { code: "uk", label: "Українська" },
] as const;

type LanguageCode = (typeof languages)[number]["code"];

declare global {
  interface Window {
    google?: {
      translate?: {
        TranslateElement: new (
          options: Record<string, unknown>,
          elementId: string,
        ) => void;
      };
    };
    googleTranslateElementInit?: () => void;
  }
}

const STORAGE_KEY = "nf-site-language";

function setTranslationCookie(language: LanguageCode) {
  const value = language === "de" ? "" : `/de/${language}`;
  const maxAge = language === "de" ? 0 : 31_536_000;
  document.cookie = `googtrans=${value};path=/;max-age=${maxAge};SameSite=Lax`;

  if (window.location.hostname.endsWith("nayeemfaisal.com")) {
    document.cookie = `googtrans=${value};path=/;domain=.nayeemfaisal.com;max-age=${maxAge};SameSite=Lax`;
  }
}

function askGoogleToTranslate(language: LanguageCode) {
  const googleSelect = document.querySelector<HTMLSelectElement>("select.goog-te-combo");
  if (!googleSelect) return false;

  googleSelect.value = language;
  googleSelect.dispatchEvent(new Event("change", { bubbles: true }));
  return true;
}

export default function LanguageSwitcher() {
  const [language, setLanguage] = useState<LanguageCode>("de");
  const [ready, setReady] = useState(false);

  useEffect(() => {
    const saved = window.localStorage.getItem(STORAGE_KEY) as LanguageCode | null;
    const supported = languages.some((entry) => entry.code === saved);
    const initial = supported && saved ? saved : "de";
    setLanguage(initial);
    document.documentElement.lang = initial;

    window.googleTranslateElementInit = () => {
      if (!window.google?.translate?.TranslateElement) return;

      const mount = document.getElementById("google_translate_element");
      if (mount && !mount.hasChildNodes()) {
        new window.google.translate.TranslateElement(
          {
            pageLanguage: "de",
            includedLanguages: languages.map((entry) => entry.code).join(","),
            autoDisplay: false,
            multilanguagePage: true,
          },
          "google_translate_element",
        );
      }

      setReady(true);
      if (initial !== "de") {
        window.setTimeout(() => askGoogleToTranslate(initial), 250);
      }
    };

    if (window.google?.translate?.TranslateElement) {
      window.googleTranslateElementInit();
      return;
    }

    if (!document.getElementById("google-translate-script")) {
      const script = document.createElement("script");
      script.id = "google-translate-script";
      script.src = "https://translate.google.com/translate_a/element.js?cb=googleTranslateElementInit";
      script.async = true;
      script.onerror = () => setReady(false);
      document.head.appendChild(script);
    }
  }, []);

  function changeLanguage(nextLanguage: LanguageCode) {
    setLanguage(nextLanguage);
    window.localStorage.setItem(STORAGE_KEY, nextLanguage);
    document.documentElement.lang = nextLanguage;
    setTranslationCookie(nextLanguage);

    if (nextLanguage === "de") {
      window.location.reload();
      return;
    }

    if (!askGoogleToTranslate(nextLanguage)) {
      window.location.reload();
    }
  }

  return (
    <aside className="language-switcher notranslate" translate="no" aria-label="Sprachauswahl">
      <span className="language-switcher__icon" aria-hidden="true">◎</span>
      <label htmlFor="site-language">Sprache</label>
      <span className="language-switcher__select">
        <select
          id="site-language"
          value={language}
          onChange={(event) => changeLanguage(event.target.value as LanguageCode)}
          aria-label="Seitensprache auswählen"
          title={ready ? "Sprache auswählen" : "Übersetzungsdienst wird geladen"}
        >
          {languages.map((entry) => (
            <option key={entry.code} value={entry.code}>{entry.label}</option>
          ))}
        </select>
      </span>
      <div id="google_translate_element" aria-hidden="true" />
    </aside>
  );
}
