import en from './locales/en.json'
import pt from './locales/pt.json'

export type Locale = 'en' | 'pt'

const catalogs: Record<Locale, Record<string, unknown>> = { en, pt }

let currentLocale: Locale = 'pt'

export function setLocale(locale: Locale) {
  currentLocale = locale
  document.documentElement.lang = locale === 'pt' ? 'pt-BR' : 'en'
}

export function getLocale(): Locale {
  return currentLocale
}

function resolve(obj: Record<string, unknown>, path: string): string | undefined {
  const parts = path.split('.')
  let cur: unknown = obj
  for (const p of parts) {
    if (cur && typeof cur === 'object' && p in (cur as object)) {
      cur = (cur as Record<string, unknown>)[p]
    } else {
      return undefined
    }
  }
  return typeof cur === 'string' ? cur : undefined
}

export function t(key: string, vars?: Record<string, string>): string {
  const raw = resolve(catalogs[currentLocale] as Record<string, unknown>, key)
    ?? resolve(catalogs.en as Record<string, unknown>, key)
    ?? key
  if (!vars) return raw
  return Object.entries(vars).reduce(
    (s, [k, v]) => s.replace(new RegExp(`\\{${k}\\}`, 'g'), v),
    raw,
  )
}
