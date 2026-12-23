import { watch, watchEffect } from 'vue';
import { createI18n } from 'vue-i18n';
import vi from './locales/vi';
import en from './locales/en';
import ja from './locales/ja';

export const languages = { vi: 'Tiếng Việt', en: 'English', ja: '日本語' };
type Language = keyof typeof languages;
const isLanguage = (value: string | null): value is Language => value !== null && Object.hasOwn(languages, value);

// The visitor's own choice, else the browser's language, else English.
function firstLanguage(): Language {
  try {
    const saved = localStorage.getItem('language');
    if (isLanguage(saved)) return saved;
  } catch {
    // Storage can be blocked; the browser's language still works.
  }
  return navigator.languages.map(tag => tag.split('-')[0]!).find(isLanguage) ?? 'en';
}

export const i18n = createI18n({ legacy: false, locale: firstLanguage(), messages: { vi, en, ja } });

const { locale } = i18n.global;
watchEffect(() => { document.documentElement.lang = locale.value; });
watch(locale, value => {
  try {
    localStorage.setItem('language', value);
  } catch {
    // The choice then lasts for this visit only.
  }
});
