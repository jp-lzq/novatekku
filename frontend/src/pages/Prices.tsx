import { Link, useSearchParams } from 'react-router-dom'
import PriceTable from '../components/PriceTable'
import { LightPage, PageHeader } from '../components/PageChrome'
import { useI18n, type Language } from '../i18n'
import { CURRENCIES, useDisplayCurrency, type Currency } from '../global/currency'
import { GlobalMarkets } from '../global/GlobalMarkets'
import { MARKETS, parseTab, tabCurrency, type Tab } from '../global/markets'
import { globalText } from '../global/text'

// Japan (store by store) first: it is the main data; the others come from the overseas collectors
const TABS: Tab[] = ['jp', 'global', 'hk', 'us']
const JAPAN_LABEL: Record<Language, string> = { ja: '日本（店舗別）', zh: '日本（按店铺）', en: 'Japan (by store)' }
const GLOBAL_LABEL: Record<Language, string> = { ja: '世界比較', zh: '全球比较', en: 'Compare markets' }

/** Prices: Japanese stores, and Hong Kong / US / all markets on tabs (?m=jp|global|hk|us). */
export default function Prices() {
  const { t, language } = useI18n()
  const [params] = useSearchParams()
  const tab = params.get('m') ? parseTab(params.get('m')) : 'jp'
  const text = globalText(language)
  const { currency, manual, choose } = useDisplayCurrency(tabCurrency(tab))

  const label = (value: Tab) => (value === 'jp' ? JAPAN_LABEL[language] : value === 'global' ? GLOBAL_LABEL[language] : text.tabs[value])
  const href = (value: Tab) => (value === 'jp' ? '/prices' : `/prices?m=${value}`)

  return (
    <LightPage>
      <PageHeader title={t('priceDetails')} />
      <main className="mx-auto max-w-6xl px-3 py-4 sm:px-4 sm:py-6">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <nav aria-label="markets" data-testid="price-tabs" className="flex gap-1 overflow-x-auto rounded-2xl bg-slate-100 p-1">
            {TABS.map((value) => (
              <Link
                key={value}
                to={href(value)}
                data-testid={`tab-${value}`}
                aria-current={tab === value ? 'page' : undefined}
                className={`flex shrink-0 items-center gap-1.5 rounded-xl px-3 py-1.5 text-sm transition-colors ${
                  tab === value ? 'bg-white font-semibold text-slate-950 shadow-sm' : 'text-slate-500 hover:text-slate-900'
                }`}
              >
                <span aria-hidden>{value === 'global' ? '🌐' : MARKETS[value].flag}</span>
                {label(value)}
              </Link>
            ))}
          </nav>
          {tab !== 'jp' && (
            <label className="flex items-center gap-2 text-xs text-slate-500">
              {text.currency}
              <select
                data-testid="currency-select"
                value={manual ?? 'auto'}
                onChange={(event) => choose(event.target.value as Currency | 'auto')}
                className="h-9 rounded-lg border border-slate-200 bg-white px-2 text-xs font-semibold text-slate-700 outline-none focus:border-violet-400"
              >
                <option value="auto">{text.auto} · {currency}</option>
                {CURRENCIES.map((value) => <option key={value} value={value}>{value}</option>)}
              </select>
            </label>
          )}
        </div>
        {tab === 'jp' ? <PriceTable /> : <GlobalMarkets tab={tab} currency={currency} />}
      </main>
    </LightPage>
  )
}
