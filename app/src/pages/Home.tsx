import {
  ArrowRight,
  AudioLines,
  Captions,
  CircleCheck,
  Clapperboard,
  Code,
  Image as ImageIcon,
  Languages,
  Mic,
  Film,
  Eraser,
  Music,
  Wand2,
  Layers,
  Maximize2,
  LayoutGrid,
  MessageSquare,
  ScanText,
  Workflow,
  type LucideIcon,
} from 'lucide-react'
import { useState } from 'react'
import { useApp } from '../App'
import { api, useFetch, type Pipeline, type Task } from '../api'
import { SetupDialog } from '../setup'
import { Badge, Card, TIER_LABEL, cx } from '../ui'

const ICONS: Record<string, LucideIcon> = { MessageSquare, Image: ImageIcon, Clapperboard, AudioLines, Captions, Code, Languages, ScanText, Mic, Film, Eraser, Music, Wand2, Layers, Maximize2 }
const TINT: Record<string, string> = {
  chat: 'from-[#2a2468] to-[#151a3a]',
  image: 'from-[#4a1f5c] to-[#1d1532]',
  music: 'from-[#43316d] to-[#211734]',
  video: 'from-[#5c2a1f] to-[#2a1518]',
  speak: 'from-[#1f4a5c] to-[#14222e]',
  transcribe: 'from-[#1f5c45] to-[#132a22]',
  code: 'from-[#2d3a5c] to-[#161c2c]',
  translate: 'from-[#5c4a1f] to-[#2a2214]',
  vision: 'from-[#1f3a5c] to-[#141e2e]',
}

export default function HomePage() {
  const { go, hw, reloadCatalog } = useApp()
  const tasks = useFetch<Task[]>('/api/tasks')
  const pipes = useFetch<{ pipelines: Pipeline[] }>('/api/pipelines')
  const [setup, setSetup] = useState<{ title: string; apps?: string[]; pipelineId?: string; then: () => void } | null>(null)

  const openTask = (t: Task, modelId?: string | null) => {
    const [page, id] = t.route.split('/')
    go({ page, id: page === 'chat' ? modelId ?? undefined : id })
  }

  const pick = (t: Task) => {
    if (t.installed_model) openTask(t, t.installed_model)
    else
      setSetup({
        title: t.title,
        apps: [t.id],
        then: () =>
          api
            .get<Task[]>('/api/tasks')
            .then((ts) => openTask(t, ts.find((x) => x.id === t.id)?.installed_model))
            .catch(() => openTask(t)),
      })
  }

  return (
    <div className="mx-auto max-w-6xl px-8 py-8">
      <div className="mb-1 text-xs uppercase tracking-wider text-accent">
        {hw ? `${hw.gpu ?? 'Your PC'} · ${TIER_LABEL[hw.tier]} tier · everything runs offline` : 'Everything runs offline'}
      </div>
      <h1 className="mb-1 text-3xl font-semibold">What do you want to do?</h1>
      <p className="mb-7 text-sm text-muted">Pick a task. AI Store chooses the best AI for your PC, sets it up in one click, and opens a ready-to-use screen.</p>

      {(tasks.error || pipes.error) && (
        <div className="mb-4 flex items-center justify-between rounded-lg border border-bad/30 bg-bad/5 p-3 text-sm text-bad">
          Could not load your tasks: {tasks.error || pipes.error}
          <button
            className="text-xs underline"
            onClick={() => {
              tasks.reload()
              pipes.reload()
            }}
          >
            Retry
          </button>
        </div>
      )}
      {!tasks.data && !tasks.error && <p className="mb-4 text-sm text-muted">Checking what is installed…</p>}
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        {(tasks.data ?? []).map((t) => {
          const Icon = ICONS[t.icon] ?? MessageSquare
          return (
            <button
              key={t.id}
              onClick={() => pick(t)}
              className={cx(
                'group flex flex-col rounded-2xl border border-line bg-gradient-to-br p-5 text-left transition hover:-translate-y-0.5 hover:border-accent/60',
                TINT[t.id] ?? 'from-panel-2 to-panel',
              )}
            >
              <Icon size={26} className="mb-4 text-white/90" />
              <div className="text-[15px] font-semibold">{t.title}</div>
              <div className="mb-4 mt-1 text-xs leading-relaxed text-muted">{t.blurb}</div>
              <div className="mt-auto flex items-center justify-between text-[11px]">
                {t.installed_model ? (
                  <span className="flex items-center gap-1 text-good">
                    <CircleCheck size={12} /> {t.installed_name}
                  </span>
                ) : t.recommended ? (
                  <span className="text-muted">1-click setup · {t.recommended.disk_gb} GB</span>
                ) : (
                  <span className="text-warn">Not available for this PC yet</span>
                )}
                <ArrowRight size={14} className="text-muted transition group-hover:translate-x-0.5 group-hover:text-text" />
              </div>
            </button>
          )
        })}
      </div>

      <div className="mb-3 mt-10 flex items-center justify-between">
        <h2 className="flex items-center gap-2 text-lg font-semibold">
          <Workflow size={18} className="text-accent" /> Ready-made workflows
        </h2>
        <button className="text-xs text-muted hover:text-text" onClick={() => go({ page: 'pipelines' })}>
          See all & make your own →
        </button>
      </div>
      <div className="grid gap-3 md:grid-cols-3">
        {(pipes.data?.pipelines ?? []).slice(0, 6).map((p) => (
          <Card
            key={p.id}
            className="p-4"
            onClick={() =>
              p.check.ready
                ? go({ page: 'pipelines', id: p.id })
                : setSetup({ title: p.name, pipelineId: p.id, then: () => go({ page: 'pipelines', id: p.id }) })
            }
          >
            <div className="mb-1 flex items-center justify-between gap-2">
              <span className="text-sm font-semibold">{p.name}</span>
              {p.check.ready ? <Badge tone="good">Ready</Badge> : <Badge tone="accent">1-click setup</Badge>}
            </div>
            <p className="line-clamp-2 text-xs text-muted">{p.description}</p>
          </Card>
        ))}
      </div>

      <Card className="mt-10 flex items-center justify-between p-5" onClick={() => go({ page: 'store' })}>
        <div className="flex items-center gap-3">
          <LayoutGrid className="text-accent" />
          <div>
            <div className="font-semibold">Browse every model</div>
            <div className="text-xs text-muted">Pick a specific model yourself, read reviews, compare versions for your PC.</div>
          </div>
        </div>
        <ArrowRight size={16} className="text-muted" />
      </Card>

      {setup && (
        <SetupDialog
          title={`Set up: ${setup.title}`}
          apps={setup.apps}
          pipelineId={setup.pipelineId}
          onClose={() => {
            setSetup(null)
            tasks.reload()
            pipes.reload()
          }}
          onReady={() => {
            const then = setup.then
            setSetup(null)
            reloadCatalog()
            then()
          }}
        />
      )}
    </div>
  )
}
