import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import ProfessionalKLineChart from '../components/ProfessionalKLineChart'
import { apiGet } from '../lib/api'
import { useI18n, type Language } from '../i18n'
import { formatMoney, type Currency } from './currency'
import { capacityLabel, sortCapacities, type MarketId } from './markets'
import type { ModelBoards } from './data'

interface OverseasQuote {
  price: number
  currency: Currency
  jpy: number | null
}

interface HistoryDay {
  day: string
  jp: number | null
  hk: OverseasQuote | null
  us: OverseasQuote | null
  fx_estimated: boolean
}

interface MarketHistory {
  model: string
  capacity: string
  days: number
  jp_product_id: number | null
  series: HistoryDay[]
}

type View = 'markets' | 'kline'
const RANGES = [30, 90] as const
const MARKET_IDS: MarketId[] = ['jp', 'hk', 'us']
const LINE_COLORS: Record<MarketId, string> = { jp: '#10b981', hk: '#e11d48', us: '#2563eb' }

const TEXT: Record<Language, {
  title: string
  markets: string
  kline: string
  days: (n: number) => string
  names: Record<MarketId, string>
  estimated: string
  empty: string
  loading: string
  noKline: string
}> = {
  ja: {
    title: '価格推移',
    markets: '3市場の比較（円換算）',
    kline: '日本のKライン',
    days: (n) => `${n}日`,
    names: { jp: '日本', hk: '香港', us: 'アメリカ' },
    estimated: '※ 為替は2026年12月21日から日ごとに保存しています。それより前の海外価格は、保存済みの最初のレートで円換算しています。',
    empty: 'この期間の価格データはまだありません。',
    loading: '読み込み中…',
    noKline: '日本の価格履歴がないため、Kラインは表示できません。',
  },
  zh: {
    title: '价格走势',
    markets: '三个市场对比（换算日元）',
    kline: '日本 K 线',
    days: (n) => `${n}天`,
    names: { jp: '日本', hk: '香港', us: '美国' },
    estimated: '※ 汇率从 2026年12月21日起每天保存。更早的海外价格按已保存的第一天汇率换算成日元。',
    empty: '这个期间还没有价格数据。',
    loading: '加载中…',
    noKline: '没有日本的价格历史，无法显示 K 线。',
  },
  en: {
    title: 'Price trend',
    markets: 'Three markets (in yen)',
    kline: 'Japan candlesticks',
    days: (n) => `${n} days`,
    names: { jp: 'Japan', hk: 'Hong Kong', us: 'United States' },
    estimated: '* Exchange rates are stored daily from 21 Dec 2026; earlier overseas prices use the first stored rate.',
    empty: 'No prices for this period yet.',
    loading: 'Loading…',
    noKline: 'No Japanese price history, so no candlestick chart.',
  },
}

export function modelCapacities(entry: ModelBoards): string[] {
  return sortCapacities([...new Set(MARKET_IDS.flatMap((id) => (entry[id] ? Object.keys(entry[id]!.prices) : [])))])
}

/** Chart rows: one per day, yen per market (null when that market has no price that day). */
export function chartRows(series: HistoryDay[]) {
  return series.map((entry) => ({
    day: entry.day.slice(5).replace('-', '/'),
    jp: entry.jp,
    hk: entry.hk?.jpy ?? null,
    us: entry.us?.jpy ?? null,
    hkLocal: entry.hk ? formatMoney(entry.hk.price, entry.hk.currency) : null,
    usLocal: entry.us ? formatMoney(entry.us.price, entry.us.currency) : null,
  }))
}

const yen = (value: number) => formatMoney(value, 'JPY')
const compactYen = (value: number) => (value >= 10000 ? `¥${Math.round(value / 1000)}k` : yen(value))

/** Price trend under a model on the overseas tabs: the three markets in yen, or Japan's candlesticks. */
export function TrendCharts({ entry }: { entry: ModelBoards }) {
  const { language } = useI18n()
  const text = TEXT[language] ?? TEXT.ja
  const capacities = modelCapacities(entry)
  const [picked, setPicked] = useState<string | null>(null)
  const capacity = picked && capacities.includes(picked) ? picked : capacities[0]
  const [days, setDays] = useState<(typeof RANGES)[number]>(90)
  const [view, setView] = useState<View>('markets')

  const history = useQuery({
    queryKey: ['prices', 'market-history', entry.model, capacity, days],
    queryFn: () => apiGet<MarketHistory>('/api/v1/prices/market-history', { params: { model: entry.model, capacity, days } }),
    enabled: Boolean(capacity),
    staleTime: 5 * 60 * 1000,
  })
  if (!capacity) return null
  const rows = chartRows(history.data?.series ?? [])
  const estimated = (history.data?.series ?? []).some((day) => day.fx_estimated)

  const chip = (active: boolean) => `rounded-full border px-2.5 py-0.5 text-xs transition-colors ${
    active ? 'border-emerald-400 bg-emerald-50 font-semibold text-emerald-800' : 'border-slate-200 text-slate-500 hover:border-slate-300'
  }`

  return (
    <section className="mt-4 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm" data-testid="trend-charts">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h3 className="text-sm font-semibold text-slate-900">{text.title}</h3>
        <div className="flex gap-1 rounded-xl bg-slate-100 p-0.5 text-xs" role="tablist">
          {(['markets', 'kline'] as View[]).map((value) => (
            <button key={value} type="button" role="tab" aria-selected={view === value} onClick={() => setView(value)}
              className={`rounded-lg px-2.5 py-1 ${view === value ? 'bg-white font-medium text-slate-900 shadow-sm' : 'text-slate-500'}`}>
              {value === 'markets' ? text.markets : text.kline}
            </button>
          ))}
        </div>
      </div>

      <div className="mt-3 flex flex-wrap items-center gap-1.5">
        {capacities.map((value) => (
          <button key={value} type="button" onClick={() => setPicked(value)} aria-pressed={value === capacity} className={chip(value === capacity)}>
            {capacityLabel(value)}
          </button>
        ))}
        {view === 'markets' && (
          <span className="ml-auto flex gap-1.5">
            {RANGES.map((value) => (
              <button key={value} type="button" onClick={() => setDays(value)} aria-pressed={value === days} className={chip(value === days)}>
                {text.days(value)}
              </button>
            ))}
          </span>
        )}
      </div>

      {view === 'markets' ? (
        <div className="mt-3">
          {history.isLoading && <p className="py-16 text-center text-sm text-slate-400">{text.loading}</p>}
          {!history.isLoading && rows.length === 0 && <p className="py-16 text-center text-sm text-slate-400">{text.empty}</p>}
          {rows.length > 0 && (
            <div className="h-64 w-full sm:h-72" data-testid="market-trend-chart">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={rows} margin={{ top: 8, right: 8, bottom: 0, left: 0 }}>
                  <CartesianGrid stroke="#eef1f4" vertical={false} />
                  <XAxis dataKey="day" tick={{ fontSize: 11, fill: '#64748b' }} minTickGap={24} />
                  <YAxis tickFormatter={compactYen} tick={{ fontSize: 11, fill: '#64748b' }} width={56} domain={['auto', 'auto']} />
                  <Tooltip
                    formatter={(value, name, item) => {
                      const local = name === 'hk' ? item.payload.hkLocal : name === 'us' ? item.payload.usLocal : null
                      return [`${yen(Number(value))}${local ? `（${local}）` : ''}`, text.names[name as MarketId]]
                    }}
                    contentStyle={{ fontSize: 12, borderRadius: 12 }}
                  />
                  <Legend formatter={(name) => text.names[name as MarketId]} wrapperStyle={{ fontSize: 12 }} />
                  {MARKET_IDS.map((id) => (
                    <Line key={id} type="monotone" dataKey={id} stroke={LINE_COLORS[id]} strokeWidth={2} dot={false} connectNulls isAnimationActive={false} />
                  ))}
                </LineChart>
              </ResponsiveContainer>
            </div>
          )}
          {estimated && <p className="mt-2 text-[11px] leading-5 text-slate-400">{text.estimated}</p>}
        </div>
      ) : history.data?.jp_product_id ? (
        <div className="mt-3" data-testid="japan-kline">
          <ProfessionalKLineChart productId={history.data.jp_product_id} language={language} />
        </div>
      ) : (
        <p className="py-16 text-center text-sm text-slate-400">{history.isLoading ? text.loading : text.noKline}</p>
      )}
    </section>
  )
}
