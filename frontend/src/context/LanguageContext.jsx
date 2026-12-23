import { createContext, useContext, useState } from 'react'
import { LANGUAGES, TRANSLATIONS } from '../i18n'

const LanguageContext = createContext(null)

export function LanguageProvider({ children }) {
  const [lang, setLangState] = useState(() => {
    const saved = localStorage.getItem('tn_police_lang')
    return LANGUAGES.includes(saved) ? saved : 'English'
  })
  const setLang = (value) => {
    setLangState(value)
    localStorage.setItem('tn_police_lang', value)
  }
  const t = (key) => TRANSLATIONS[lang]?.[key] ?? TRANSLATIONS.English[key] ?? key
  return <LanguageContext.Provider value={{ lang, setLang, t }}>{children}</LanguageContext.Provider>
}

export const useLanguage = () => useContext(LanguageContext)
