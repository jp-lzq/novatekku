import { useEffect, useState } from 'react'
import type { Language } from '../i18n'

// What the wait looks like.  An answer takes about 1 second to prepare (question, prices) and
// 4–8 seconds for the model, so the stages follow that order; the seconds counter shows it is alive.
const STAGES: Record<Language, string[]> = {
  ja: ['質問を読み取っています…', '価格データを確認しています…', '回答を作成しています…', 'もう少しお待ちください…'],
  zh: ['正在理解问题…', '正在核对价格数据…', '正在生成回答…', '马上就好…'],
  en: ['Reading your question…', 'Checking price data…', 'Writing the answer…', 'Almost there…'],
}
const STAGE_STARTS_MS = [0, 1200, 3500, 10000]
const SECONDS_FROM_MS = 3000 // a counter for the first seconds only adds noise

export function stageAt(elapsedMs: number): number {
  let stage = 0
  STAGE_STARTS_MS.forEach((start, index) => {
    if (elapsedMs >= start) stage = index
  })
  return stage
}

function useElapsed(): number {
  const [started] = useState(() => Date.now())
  const [elapsed, setElapsed] = useState(0)
  useEffect(() => {
    const timer = window.setInterval(() => setElapsed(Date.now() - started), 250)
    return () => window.clearInterval(timer)
  }, [started])
  return elapsed
}

/** Shown while waiting for an answer: bouncing dots, the current step and the seconds waited. */
export function AIProgress({ language, compact = false }: { language: Language; compact?: boolean }) {
  const elapsed = useElapsed()
  const text = (STAGES[language] ?? STAGES.ja)[stageAt(elapsed)]
  return (
    <div className={`flex items-center gap-2.5 ${compact ? 'px-1 py-2' : 'px-4 py-3.5'}`} role="status" aria-live="polite" data-testid="ai-progress">
      <span className="flex gap-1" aria-hidden>
        {[0, 150, 300].map((delay) => <span key={delay} className="h-1.5 w-1.5 animate-bounce rounded-full bg-slate-400" style={{ animationDelay: `${delay}ms` }} />)}
      </span>
      <span className="text-sm text-slate-500">{text}</span>
      {elapsed >= SECONDS_FROM_MS && <span className="text-xs tabular-nums text-slate-400">{Math.floor(elapsed / 1000)}s</span>}
    </div>
  )
}

const TYPE_TOTAL_MS = 900 // a long answer still appears within a second
const TYPE_MS_PER_CHAR = 12

function prefersReducedMotion(): boolean {
  return typeof window !== 'undefined' && window.matchMedia?.('(prefers-reduced-motion: reduce)').matches === true
}

/** Reveals an answer from left to right once, when it first appears. */
export function TypedText({ text, className }: { text: string; className?: string }) {
  const [shown, setShown] = useState(() => (prefersReducedMotion() ? text.length : 0))
  useEffect(() => {
    if (shown >= text.length) return
    const duration = Math.min(TYPE_TOTAL_MS, text.length * TYPE_MS_PER_CHAR)
    const started = performance.now()
    let frame = 0
    const step = (now: number) => {
      const done = Math.min(1, (now - started) / duration)
      setShown(Math.ceil(text.length * done))
      if (done < 1) frame = requestAnimationFrame(step)
    }
    frame = requestAnimationFrame(step)
    return () => cancelAnimationFrame(frame)
    // runs once per answer: the text of a message does not change after it arrives
  }, [text])
  return <p className={className}>{text.slice(0, shown)}</p>
}
