import { useEffect, useRef } from 'react'
import { useSearchParams } from 'react-router-dom'
import { useI18n } from '../i18n'
import { GlobalBoard, MarketTable, StoreRanking } from './boards'
import { useFxRates, type Currency } from './currency'
import { useGlobalBoards, useMarketStores, type ModelBoards } from './data'
import { MARKETS, basePrice, capacityLabel, generationOf, modelSlug, japanTime, type MarketId, type Tab } from './markets'
import { globalText } from './text'
import { Money, PhoneArt } from './ui'
import { TrendCharts } from './TrendCharts'
import { WhereToSell } from './whereToSell'

const MARKET_IDS: MarketId[] = ['jp', 'hk', 'us']

interface Generation {
  number: number
  models: ModelBoards[]
}

/**
 * Hong Kong / US / all-market prices by generation and model, shown inside the Prices page
 * (?m=global|hk|us).  Generations on the left, one model at a time chosen with tabs.
 */
export function GlobalMarkets({ tab, currency }: { tab: Exclude<Tab, 'jp'>; currency: Currency }) {
  const [params, setParams] = useSearchParams()
  const { language } = useI18n()
  const text = globalText(language)
  const { rates, updatedAt } = useFxRates()
  const { models, updated, isLoading, isError } = useGlobalBoards()

  const visible = tab === 'global'
    ? models.filter((entry) => MARKET_IDS.filter((id) => entry[id]).length >= 2)
    : models.filter((entry) => entry[tab])
  const generations: Generation[] = []
  for (const entry of visible) {
    const number = generationOf(entry.model)
    const group = generations.find((item) => item.number === number)
    if (group) group.models.push(entry)
    else generations.push({ number, models: [entry] })
  }

  // ?model=<slug> selects that model (and its generation)
  const linkedModel = params.get('model')
  const linkedGeneration = visible.find((entry) => modelSlug(entry.model) === linkedModel)
  const wanted = Number(params.get('gen')) || (linkedGeneration ? generationOf(linkedGeneration.model) : 0)
  const selected = generations.find((item) => item.number === wanted) ?? generations[0]

  // one model of the generation at a time, chosen with the tabs above it (?model=<slug>)
  const shown = selected?.models.find((entry) => modelSlug(entry.model) === linkedModel) ?? selected?.models[0]

  const chooseModel = (entry: ModelBoards) => {
    const next = new URLSearchParams(params)
    next.set('model', modelSlug(entry.model))
    setParams(next, { replace: true }) // switching tabs should not fill the Back history
  }

  const select = (generation: Generation) => {
    const next = new URLSearchParams(params)
    next.set('gen', String(generation.number))
    next.delete('model')
    setParams(next) // new history entry, so Back returns to the previous generation
  }

  const marketUpdated = tab === 'hk' || tab === 'us' ? updated[tab] : null
  // the US lists every buyer; Hong Kong is shown as one market ("香港"), so it has no ranking
  const usStores = useMarketStores('us', tab === 'us')
  const hkStores = useMarketStores('hk', tab === 'hk')

  return (
    <div data-testid="global-markets">
      <section className="flex flex-wrap items-end justify-between gap-3">
        <p className="max-w-2xl text-sm text-slate-500">{text.subtitle}</p>
        <p className="text-xs text-slate-500">
          {text.models(visible.length)}
          {marketUpdated ? ` · ${text.priceUpdated(japanTime(marketUpdated))}` : ''}
          {updatedAt ? ` · ${text.rateNote(updatedAt.replace('T', ' ').slice(0, 16))}` : ''}
        </p>
      </section>

      {(tab === 'hk' || tab === 'us') && <p className="mt-4 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-xs text-slate-500">{text.marketNote[tab]}</p>}
      {isLoading && <p className="mt-8 text-sm text-slate-500">{text.loading}</p>}
      {isError && <p className="mt-8 text-sm text-rose-600">{text.noData}</p>}
      {!isLoading && !isError && generations.length === 0 && <p className="mt-8 text-sm text-slate-500">{text.noData}</p>}

      {selected && (
        <div className="mt-6 grid gap-4 lg:grid-cols-[220px_minmax(0,1fr)]">
          {/* Generation list: a column on desktop, a horizontal strip on phones */}
          <nav aria-label="generations" data-testid="generation-list" className="flex gap-2 overflow-x-auto pb-1 lg:sticky lg:top-28 lg:flex-col lg:self-start lg:overflow-visible lg:pb-0">
            {generations.map((generation) => (
              <GenerationItem key={generation.number} generation={generation} tab={tab} active={generation === selected} currency={currency} rates={rates} onSelect={() => select(generation)} />
            ))}
          </nav>

          <div className="min-w-0" data-testid="generation-detail">
            {selected.models.length > 1 && (
              <div role="tablist" aria-label="models" data-testid="model-tabs" className="mb-4 flex gap-2 overflow-x-auto pb-1">
                {selected.models.map((entry) => {
                  const active = entry === shown
                  const board = tab === 'global' ? (entry.jp ?? entry.hk ?? entry.us)! : entry[tab]!
                  return (
                    <button
                      key={entry.model}
                      type="button"
                      role="tab"
                      aria-selected={active}
                      onClick={() => chooseModel(entry)}
                      data-testid={`model-tab-${modelSlug(entry.model)}`}
                      className={`flex shrink-0 items-center gap-2 rounded-xl border px-3 py-2 text-sm transition-colors ${
                        active ? 'border-emerald-400 bg-emerald-50 font-semibold text-slate-900' : 'border-slate-200 bg-white text-slate-700 hover:border-slate-300'
                      }`}
                    >
                      <PhoneArt model={entry.model} color={board.colors[0]?.code ?? 'silver'} width={14} />
                      {entry.model}
                    </button>
                  )
                })}
              </div>
            )}
            {shown && (
              <section key={shown.model} id={`model-${modelSlug(shown.model)}`} data-testid="model-detail">
                <h2 className="mb-3 text-xl font-semibold">{shown.model}</h2>
                {tab === 'global'
                  ? <GlobalBoard entry={shown} currency={currency} rates={rates} />
                  : <MarketTable board={shown[tab]!} currency={currency} rates={rates} />}
                {tab === 'global' && <WhereToSell model={shown.model} tone="light" />}
                <TrendCharts key={shown.model} entry={shown} />
                {(tab === 'us' || tab === 'hk') && <StoreRanking model={shown.model} data={tab === 'us' ? usStores.data : hkStores.data} currency={currency} rates={rates} />}
              </section>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

function GenerationItem({ generation, tab, active, currency, rates, onSelect }: {
  generation: Generation
  tab: Tab
  active: boolean
  currency: Currency
  rates: Partial<Record<Currency, number>>
  onSelect: () => void
}) {
  const { language } = useI18n()
  const text = globalText(language)
  const ref = useRef<HTMLButtonElement>(null)
  useEffect(() => {
    // keep the selected generation visible in the horizontal strip on phones
    if (active) ref.current?.scrollIntoView({ block: 'nearest', inline: 'center' })
  }, [active])
  const lead = generation.models[0]
  const board = tab === 'global' ? (lead.jp ?? lead.hk ?? lead.us)! : lead[tab]!
  const base = basePrice(board)
  return (
    <button
      ref={ref}
      type="button"
      onClick={onSelect}
      aria-current={active ? 'true' : undefined}
      data-testid={`gen-${generation.number}`}
      className={`flex shrink-0 items-center gap-3 rounded-xl border px-3 py-2.5 text-left transition-colors lg:w-full ${
        active ? 'border-emerald-400 bg-emerald-50' : 'border-slate-200 bg-white hover:border-slate-300'
      }`}
    >
      <PhoneArt model={lead.model} color={board.colors[0]?.code ?? 'silver'} width={22} />
      <span className="min-w-0">
        <span className="block whitespace-nowrap text-sm font-semibold">iPhone {generation.number}</span>
        <span className="block whitespace-nowrap text-xs text-slate-500">{text.models(generation.models.length)}</span>
        {base?.price != null && tab !== 'global' && (
          <span className="block whitespace-nowrap text-xs text-slate-500">
            {capacityLabel(base.capacity)} {text.upTo} <Money amount={base.price} from={board.currency} to={currency} rates={rates} size="sm" compact />
          </span>
        )}
        {tab === 'global' && <span className="block text-xs">{MARKET_IDS.filter((id) => generation.models.some((entry) => entry[id])).map((id) => MARKETS[id].flag).join(' ')}</span>}
      </span>
    </button>
  )
}
