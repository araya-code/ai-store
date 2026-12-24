import { Download, Heart, Search, Star } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useApp } from '../App'
import type { Model } from '../api'
import { Badge, CATEGORIES, Card, Cover, LicenseBadge, TIER_LABEL, VerdictBadge, cx, inputCls } from '../ui'

const compact = (n: number) => (n >= 1e6 ? `${(n / 1e6).toFixed(1)}M` : n >= 1e3 ? `${Math.round(n / 1e3)}k` : String(n))
const FIT_RANK: Record<string, number> = { great: 0, ok: 1, slow: 2, no: 3 }

export function ModelCard({ m }: { m: Model }) {
  const { go } = useApp()
  return (
    <Card onClick={() => go({ page: 'model', id: m.id })} className="flex flex-col overflow-hidden">
      <Cover model={m} className="h-32" />
      <div className="flex flex-1 flex-col gap-2 p-4">
        <div className="flex items-start justify-between gap-2">
          <div className="min-w-0">
            <div className="truncate font-semibold">{m.name}</div>
            <div className="truncate text-xs text-muted">{m.publisher}</div>
          </div>
          {m.installed ? <Badge tone="good">Installed</Badge> : !m.available ? <Badge>Coming soon</Badge> : null}
        </div>
        <p className="line-clamp-2 text-[13px] leading-snug text-muted">{m.summary}</p>
        <div className="mt-auto flex flex-wrap gap-1.5 pt-1">
          <VerdictBadge level={m.verdict.level} />
          <LicenseBadge license={m.license} />
        </div>
        <div className="flex items-center gap-3 text-[11px] text-muted">
          {m.stats && (
            <>
              <span className="flex items-center gap-1">
                <Heart size={11} /> {compact(m.stats.likes)}
              </span>
              <span className="flex items-center gap-1">
                <Download size={11} /> {compact(m.stats.downloads)}
              </span>
            </>
          )}
          {m.rating.avg && (
            <span className="flex items-center gap-1">
              <Star size={11} /> {m.rating.avg}
            </span>
          )}
        </div>
      </div>
    </Card>
  )
}

export default function StorePage() {
  const { models, hw } = useApp()
  const [q, setQ] = useState('')
  const [cat, setCat] = useState<string | null>(null)
  const [fits, setFits] = useState(false)
  const [commercial, setCommercial] = useState(false)
  const [installable, setInstallable] = useState(false)

  const list = useMemo(() => {
    const s = q.toLowerCase().trim()
    return models
      .filter((m) => !cat || m.category === cat)
      .filter((m) => !fits || m.verdict.level !== 'no')
      .filter((m) => !commercial || m.license.commercial === 'yes')
      .filter((m) => !installable || m.available)
      .filter((m) => !s || [m.name, m.publisher, m.summary, ...m.tags].join(' ').toLowerCase().includes(s))
      .sort((a, b) => Number(b.available) - Number(a.available) || FIT_RANK[a.verdict.level] - FIT_RANK[b.verdict.level] || b.quality - a.quality)
  }, [models, q, cat, fits, commercial, installable])

  const picks = useMemo(() => {
    const best: Record<string, Model> = {}
    for (const m of models) {
      if (!m.available || m.verdict.level === 'no' || m.verdict.level === 'slow') continue
      const k = m.category
      if (!best[k] || m.quality > best[k].quality) best[k] = m
    }
    return Object.values(best).slice(0, 6)
  }, [models])

  return (
    <div className="mx-auto max-w-7xl px-8 py-7">
      {hw && (
        <div className="mb-8 overflow-hidden rounded-2xl border border-line bg-gradient-to-br from-[#1d1740] via-panel to-[#0f2a2a] p-6">
          <div className="text-xs font-medium uppercase tracking-wider text-[#b3a9ff]">Picked for your PC</div>
          <h1 className="mt-1 text-2xl font-semibold">
            {hw.gpu ?? 'CPU only'} · {TIER_LABEL[hw.tier]} tier
          </h1>
          <p className="mt-1 max-w-2xl text-sm text-muted">
            {hw.vram_gb} GB graphics memory, {hw.ram_gb} GB RAM, {hw.disk_free_gb} GB free disk. Every model below is rated for this machine, and the
            install picks the best version (Eco, Balanced, High or Max) automatically.
          </p>
          <div className="mt-5 grid grid-cols-2 gap-3 md:grid-cols-3 xl:grid-cols-6">
            {picks.map((m) => (
              <PickTile key={m.id} m={m} />
            ))}
          </div>
        </div>
      )}

      <div className="mb-4 flex flex-wrap items-center gap-3">
        <div className="relative min-w-64 flex-1">
          <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-muted" />
          <input className={cx(inputCls, 'pl-9')} placeholder="Search models, e.g. 'subtitles', 'hindi voice', '3d'" value={q} onChange={(e) => setQ(e.target.value)} />
        </div>
        <Toggle on={fits} set={setFits}>
          Fits my PC
        </Toggle>
        <Toggle on={commercial} set={setCommercial}>
          Commercial-safe only
        </Toggle>
        <Toggle on={installable} set={setInstallable}>
          Installable now
        </Toggle>
      </div>
      <div className="mb-6 flex flex-wrap gap-2">
        <Chip on={!cat} onClick={() => setCat(null)}>
          All ({models.length})
        </Chip>
        {CATEGORIES.filter((c) => models.some((m) => m.category === c.id)).map((c) => (
          <Chip key={c.id} on={cat === c.id} onClick={() => setCat(cat === c.id ? null : c.id)}>
            <c.icon size={13} /> {c.label}
          </Chip>
        ))}
      </div>
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
        {list.map((m) => (
          <ModelCard key={m.id} m={m} />
        ))}
      </div>
      {list.length === 0 && <p className="py-16 text-center text-sm text-muted">No models match these filters.</p>}
    </div>
  )
}

function PickTile({ m }: { m: Model }) {
  const { go } = useApp()
  const cat = CATEGORIES.find((c) => c.id === m.category)
  return (
    <button onClick={() => go({ page: 'model', id: m.id })} className="rounded-xl border border-white/10 bg-black/25 p-3 text-left transition hover:border-accent/60">
      <div className="mb-1 flex items-center gap-1.5 text-[11px] text-muted">{cat && <cat.icon size={12} />} {cat?.label}</div>
      <div className="truncate text-sm font-semibold">{m.name}</div>
      <div className="mt-1 text-[11px] text-good">{m.verdict.text.replace(' on your PC', '')}</div>
    </button>
  )
}

function Toggle({ on, set, children }: { on: boolean; set: (v: boolean) => void; children: React.ReactNode }) {
  return (
    <button
      onClick={() => set(!on)}
      className={cx('rounded-lg border px-3 py-2 text-sm transition', on ? 'border-accent bg-accent/15 text-text' : 'border-line text-muted hover:text-text')}
    >
      {children}
    </button>
  )
}

function Chip({ on, onClick, children }: { on: boolean; onClick: () => void; children: React.ReactNode }) {
  return (
    <button
      onClick={onClick}
      className={cx(
        'flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs transition',
        on ? 'border-accent bg-accent/20 text-text' : 'border-line text-muted hover:text-text',
      )}
    >
      {children}
    </button>
  )
}
