import {
  ArrowLeft,
  ArrowRight,
  AudioLines,
  Captions,
  Check,
  CircleCheck,
  Clapperboard,
  Code,
  Cpu,
  HardDrive,
  Image as ImageIcon,
  Languages,
  MessageSquare,
  ScanText,
  ShieldCheck,
  Sparkles,
  type LucideIcon,
} from 'lucide-react'
import { useState } from 'react'
import { useFetch, type Hardware, type Task, type Tier } from './api'
import { SetupDialog, appName } from './setup'
import { Badge, Button, Card, TIER_LABEL, cx } from './ui'

const WELCOME_KEY = 'aistore.welcomed'

export function needsWelcome(): boolean {
  try {
    return localStorage.getItem(WELCOME_KEY) !== '1'
  } catch {
    return false
  }
}

const ICONS: Record<string, LucideIcon> = {
  MessageSquare,
  Image: ImageIcon,
  Clapperboard,
  AudioLines,
  Captions,
  Code,
  Languages,
  ScanText,
}

const TINT: Record<string, string> = {
  chat: 'from-[#2a2468] to-[#151a3a]',
  image: 'from-[#4a1f5c] to-[#1d1532]',
  video: 'from-[#5c2a1f] to-[#2a1518]',
  speak: 'from-[#1f4a5c] to-[#14222e]',
  transcribe: 'from-[#1f5c45] to-[#132a22]',
  code: 'from-[#2d3a5c] to-[#161c2c]',
  translate: 'from-[#5c4a1f] to-[#2a2214]',
  vision: 'from-[#1f3a5c] to-[#141e2e]',
}

const TIER_MEANING: Record<Tier, string> = {
  eco: 'Best for lightweight, fast models on CPU or entry-level graphics.',
  balanced: 'Great for everyday chat, image generation, and voice tools.',
  high: 'Runs large, high-quality models smoothly on your graphics card.',
  max: 'Handles the biggest flagship models at top speed.',
}

export default function Welcome({ onDone }: { onDone: () => void }) {
  const hw = useFetch<Hardware>('/api/hardware')
  const tasks = useFetch<Task[]>('/api/tasks')
  const [step, setStep] = useState<1 | 2 | 3>(1)
  const [picked, setPicked] = useState<string[]>([])
  const [setupOpen, setSetupOpen] = useState(false)

  const finish = () => {
    try {
      localStorage.setItem(WELCOME_KEY, '1')
    } catch {
      /* ignore storage errors */
    }
    onDone()
  }

  const toggleTask = (id: string) => {
    setPicked((cur) => (cur.includes(id) ? cur.filter((x) => x !== id) : [...cur, id]))
  }

  const pickedTasks = (tasks.data ?? []).filter((t) => picked.includes(t.id))
  const pickedApps = Array.from(new Set(pickedTasks.map((t) => t.id)))
  const totalGb = pickedTasks.reduce((sum, t) => sum + (t.recommended?.disk_gb ?? 0), 0)

  const h = hw.data
  const tierRule = h ? h.tiers.find((t) => t.id === h.tier)?.rule : null

  return (
    <div className="fixed inset-0 z-40 flex flex-col overflow-y-auto bg-bg bg-[radial-gradient(ellipse_at_top,_rgba(124,108,255,0.14),_transparent_55%)]">
      <header className="mx-auto flex w-full max-w-4xl items-center justify-between px-8 pt-7">
        <div className="flex items-center gap-2.5">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-accent to-accent-2 text-sm font-bold text-white">
            AI
          </div>
          <span className="text-sm font-semibold">AI Store</span>
        </div>

        <div className="flex items-center gap-2" aria-label={`Step ${step} of 3`}>
          {[1, 2, 3].map((n) => (
            <span
              key={n}
              className={cx(
                'h-2 rounded-full transition-all',
                n === step ? 'w-6 bg-accent' : n < step ? 'w-2 bg-accent/60' : 'w-2 bg-line',
              )}
            />
          ))}
        </div>

        <button onClick={finish} className="text-xs font-medium text-muted transition hover:text-text">
          Skip for now
        </button>
      </header>

      <div className="mx-auto flex w-full max-w-4xl flex-1 flex-col justify-center px-8 py-10">
        {step === 1 && (
          <div className="space-y-7">
            <div className="space-y-3">
              <div className="inline-flex items-center gap-1.5 rounded-full border border-accent/30 bg-accent/10 px-3 py-1 text-xs font-medium text-[#c4bbff]">
                <ShieldCheck size={13} /> 100% offline &amp; private
              </div>
              <h1 className="text-3xl font-semibold tracking-tight sm:text-4xl">
                Welcome to AI Store: free AI that runs on your PC, offline and private.
              </h1>
              <p className="max-w-2xl text-base text-muted">
                No subscriptions, no cloud accounts, and nothing leaves your computer. We checked your hardware so we only recommend models that run well here.
              </p>
            </div>

            <Card className="p-6">
              {hw.error && !h ? (
                <div className="flex items-center justify-between text-sm text-bad">
                  <span>Could not detect your PC hardware: {hw.error}</span>
                  <Button variant="outline" onClick={hw.reload}>
                    Retry
                  </Button>
                </div>
              ) : !h ? (
                <p className="text-sm text-muted">Checking your PC hardware…</p>
              ) : (
                <div className="space-y-5">
                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <div className="flex items-center gap-2.5">
                      <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-accent/15 text-accent">
                        <Cpu size={20} />
                      </div>
                      <div>
                        <div className="text-xs text-muted">Detected PC tier</div>
                        <div className="text-lg font-semibold">{TIER_LABEL[h.tier]} tier</div>
                      </div>
                    </div>
                    <Badge tone="accent" className="px-2.5 py-1 text-xs">
                      {TIER_LABEL[h.tier]}
                    </Badge>
                  </div>

                  <p className="text-sm text-text">
                    {TIER_MEANING[h.tier]}
                    {tierRule ? <span className="text-muted"> ({tierRule})</span> : null}
                  </p>

                  <div className="grid gap-3 sm:grid-cols-3">
                    <div className="rounded-xl border border-line bg-panel-2 p-3.5">
                      <div className="text-xs text-muted">Graphics card</div>
                      <div className="mt-1 truncate text-sm font-medium">{h.gpu ?? 'CPU only (no dedicated GPU)'}</div>
                    </div>
                    <div className="rounded-xl border border-line bg-panel-2 p-3.5">
                      <div className="text-xs text-muted">Graphics memory (VRAM)</div>
                      <div className="mt-1 text-sm font-medium">{h.vram_gb} GB</div>
                    </div>
                    <div className="rounded-xl border border-line bg-panel-2 p-3.5">
                      <div className="text-xs text-muted">System memory (RAM)</div>
                      <div className="mt-1 text-sm font-medium">{h.ram_gb} GB</div>
                    </div>
                  </div>
                </div>
              )}
            </Card>

            <div className="flex items-center justify-between pt-2">
              <button onClick={finish} className="text-sm text-muted hover:text-text">
                Skip for now
              </button>
              <Button onClick={() => setStep(2)}>
                Next <ArrowRight size={15} />
              </Button>
            </div>
          </div>
        )}

        {step === 2 && (
          <div className="space-y-6">
            <div className="space-y-2">
              <h1 className="text-3xl font-semibold tracking-tight">What do you want to do first?</h1>
              <p className="text-sm text-muted">
                Pick one or more tasks. AI Store will pick the best model for your PC and set everything up for you.
              </p>
            </div>

            {tasks.error && !tasks.data && (
              <div className="flex items-center justify-between rounded-lg border border-bad/30 bg-bad/5 p-3 text-sm text-bad">
                <span>Could not load tasks: {tasks.error}</span>
                <Button variant="outline" onClick={tasks.reload}>
                  Retry
                </Button>
              </div>
            )}

            {!tasks.data && !tasks.error && <p className="text-sm text-muted">Loading available tasks…</p>}

            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
              {(tasks.data ?? []).map((t) => {
                const Icon = ICONS[t.icon] ?? MessageSquare
                const selected = picked.includes(t.id)
                const unavailable = !t.installed_model && !t.recommended
                return (
                  <button
                    key={t.id}
                    type="button"
                    disabled={unavailable}
                    onClick={() => toggleTask(t.id)}
                    className={cx(
                      'relative flex flex-col rounded-2xl border bg-gradient-to-br p-4 text-left transition',
                      TINT[t.id] ?? 'from-panel-2 to-panel',
                      unavailable && 'cursor-not-allowed opacity-50',
                      selected ? 'border-accent ring-2 ring-accent/40' : 'border-line hover:border-accent/50',
                    )}
                  >
                    <div className="mb-3 flex items-center justify-between">
                      <Icon size={24} className="text-white/90" />
                      <span
                        className={cx(
                          'flex h-5 w-5 items-center justify-center rounded-full border text-white transition',
                          selected ? 'border-accent bg-accent' : 'border-line bg-panel/60',
                        )}
                      >
                        {selected && <Check size={12} />}
                      </span>
                    </div>
                    <div className="text-[15px] font-semibold">{t.title}</div>
                    <div className="mb-3 mt-1 text-xs leading-relaxed text-muted">{t.blurb}</div>
                    <div className="mt-auto text-[11px]">
                      {t.installed_model ? (
                        <span className="flex items-center gap-1 text-good">
                          <CircleCheck size={12} /> {t.installed_name} (installed)
                        </span>
                      ) : t.recommended ? (
                        <span className="text-text/90">
                          {t.recommended.name} · {t.recommended.disk_gb} GB
                        </span>
                      ) : (
                        <span className="text-warn">Not available for this PC yet</span>
                      )}
                    </div>
                  </button>
                )
              })}
            </div>

            <div className="flex flex-wrap items-center justify-between gap-3 pt-2">
              <div className="flex items-center gap-4">
                <Button variant="ghost" onClick={() => setStep(1)}>
                  <ArrowLeft size={15} /> Back
                </Button>
                <button onClick={finish} className="text-sm text-muted hover:text-text">
                  Skip for now
                </button>
              </div>
              <div className="flex items-center gap-3">
                {picked.length > 0 && totalGb > 0 && (
                  <span className="flex items-center gap-1.5 text-xs text-muted">
                    <HardDrive size={13} /> ~{totalGb.toFixed(1)} GB download
                  </span>
                )}
                <Button
                  disabled={picked.length === 0}
                  onClick={() => {
                    setStep(3)
                    setSetupOpen(true)
                  }}
                >
                  {picked.length === 0 ? 'Pick at least 1 task' : `Set up (${picked.length})`} <ArrowRight size={15} />
                </Button>
              </div>
            </div>
          </div>
        )}

        {step === 3 && (
          <div className="space-y-6">
            <div className="space-y-2">
              <h1 className="text-3xl font-semibold tracking-tight">Set up your AI tools</h1>
              <p className="text-sm text-muted">
                Review the recommended models and licenses in the setup window, then start the download.
              </p>
            </div>

            <Card className="space-y-4 p-6">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <div className="text-sm font-medium">Selected tasks</div>
                  <div className="text-xs text-muted">
                    {pickedApps.map((a) => appName(a)).join(' · ')}
                  </div>
                </div>
                <Button onClick={() => setSetupOpen(true)}>
                  <Sparkles size={15} /> Open setup
                </Button>
              </div>
            </Card>

            <div className="flex items-center justify-between pt-2">
              <div className="flex items-center gap-4">
                <Button variant="ghost" onClick={() => setStep(2)}>
                  <ArrowLeft size={15} /> Back
                </Button>
                <button onClick={finish} className="text-sm text-muted hover:text-text">
                  Skip for now
                </button>
              </div>
              <Button variant="outline" onClick={finish}>
                Done
              </Button>
            </div>
          </div>
        )}
      </div>

      {setupOpen && (
        <SetupDialog
          title="Set up your AI tools"
          apps={pickedApps}
          onClose={() => setSetupOpen(false)}
          onReady={finish}
        />
      )}
    </div>
  )
}
