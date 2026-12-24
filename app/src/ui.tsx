import {
  AudioLines,
  Box,
  Bug,
  CircleCheck,
  Code,
  Eye,
  Film,
  Image as ImageIcon,
  Languages,
  LoaderCircle,
  MessageSquare,
  Music,
  Sparkles,
  TriangleAlert,
  Wand2,
  X,
  type LucideIcon,
} from 'lucide-react'
import { useEffect, useState, type ReactNode } from 'react'
import type { Job, Level, Model, Tier } from './api'
import { reportJobError } from './report'

export const cx = (...c: (string | false | null | undefined)[]) => c.filter(Boolean).join(' ')

export function Button({
  children,
  onClick,
  variant = 'primary',
  disabled,
  className,
  type = 'button',
  title,
}: {
  children: ReactNode
  onClick?: () => void
  variant?: 'primary' | 'ghost' | 'outline' | 'danger'
  disabled?: boolean
  className?: string
  type?: 'button' | 'submit'
  title?: string
}) {
  const base =
    'inline-flex items-center justify-center gap-2 rounded-lg px-3.5 py-2 text-sm font-medium transition disabled:opacity-40 disabled:cursor-not-allowed whitespace-nowrap'
  const v = {
    primary: 'bg-accent text-white hover:brightness-110',
    ghost: 'text-muted hover:text-text hover:bg-panel-2',
    outline: 'border border-line text-text hover:bg-panel-2',
    danger: 'border border-bad/40 text-bad hover:bg-bad/10',
  }[variant]
  return (
    <button type={type} title={title} className={cx(base, v, className)} onClick={onClick} disabled={disabled}>
      {children}
    </button>
  )
}

export function Card({ children, className, onClick }: { children: ReactNode; className?: string; onClick?: () => void }) {
  return (
    <div
      onClick={onClick}
      className={cx('rounded-xl border border-line bg-panel', onClick && 'cursor-pointer hover:border-accent/50 transition', className)}
    >
      {children}
    </div>
  )
}

export function Badge({ children, tone = 'muted', className }: { children: ReactNode; tone?: 'muted' | 'good' | 'warn' | 'bad' | 'accent'; className?: string }) {
  const t = {
    muted: 'bg-panel-2 text-muted border-line',
    good: 'bg-good/10 text-good border-good/30',
    warn: 'bg-warn/10 text-warn border-warn/30',
    bad: 'bg-bad/10 text-bad border-bad/30',
    accent: 'bg-accent/15 text-[#b3a9ff] border-accent/30',
  }[tone]
  return <span className={cx('inline-flex items-center gap-1 rounded-md border px-1.5 py-0.5 text-[11px] font-medium', t, className)}>{children}</span>
}

export const TIER_LABEL: Record<Tier, string> = { eco: 'Eco', balanced: 'Balanced', high: 'High', max: 'Max' }

export function TierBadge({ tier }: { tier: Tier }) {
  return <Badge tone="accent">{TIER_LABEL[tier]}</Badge>
}

const LEVEL_TONE: Record<Level, 'good' | 'warn' | 'bad'> = { great: 'good', ok: 'good', slow: 'warn', no: 'bad' }
const LEVEL_SHORT: Record<Level, string> = { great: 'Runs great', ok: 'Runs (tight)', slow: 'Runs slowly', no: 'Too heavy' }

export function VerdictBadge({ level, long }: { level: Level; long?: string }) {
  return (
    <Badge tone={LEVEL_TONE[level]}>
      {level === 'no' ? <TriangleAlert size={11} /> : <CircleCheck size={11} />}
      {long || LEVEL_SHORT[level]}
    </Badge>
  )
}

export function LicenseBadge({ license }: { license: Model['license'] }) {
  if (license.commercial === 'yes') return <Badge tone="good">{license.id} · commercial OK</Badge>
  if (license.commercial === 'no') return <Badge tone="bad">Non-commercial</Badge>
  if (license.commercial === 'conditional') return <Badge tone="warn">{license.id} · conditions</Badge>
  return <Badge>License unknown</Badge>
}

export function Progress({ value, className }: { value: number; className?: string }) {
  return (
    <div className={cx('h-1.5 w-full overflow-hidden rounded-full bg-panel-2', className)}>
      <div className="h-full rounded-full bg-gradient-to-r from-accent to-accent-2 transition-all" style={{ width: `${Math.round(value * 100)}%` }} />
    </div>
  )
}

export function JobBox({ job, onCancel }: { job: Job | null; onCancel?: () => void }) {
  if (!job) return null
  return (
    <div className="rounded-lg border border-line bg-panel-2 p-3 text-sm">
      <div className="mb-2 flex items-center justify-between gap-3">
        <span className="flex items-center gap-2 font-medium">
          {job.status === 'running' || job.status === 'queued' ? <LoaderCircle size={14} className="animate-spin text-accent" /> : null}
          {job.status === 'done' ? <CircleCheck size={14} className="text-good" /> : null}
          {job.status === 'error' ? <TriangleAlert size={14} className="text-bad" /> : null}
          {job.title}
        </span>
        <span className="text-xs text-muted">{Math.round(job.progress * 100)}%</span>
      </div>
      <Progress value={job.progress} />
      <div className="mt-2 flex items-center justify-between gap-2">
        <span className="truncate text-xs text-muted">{job.status === 'cancelled' ? 'Cancelled' : job.status === 'error' ? '' : job.message}</span>
        {onCancel && (job.status === 'running' || job.status === 'queued') && (
          <button className="text-xs text-muted hover:text-bad" onClick={onCancel}>
            Cancel
          </button>
        )}
      </div>
      {job.error && <pre className="mt-2 max-h-40 overflow-auto whitespace-pre-wrap rounded bg-bad/10 p-2 text-xs text-bad">{job.error}</pre>}
      {job.status === 'error' && (
        <div className="mt-2 flex justify-end">
          <button
            type="button"
            onClick={() => void reportJobError(job)}
            className="inline-flex items-center gap-1.5 rounded border border-bad/40 px-2.5 py-1 text-xs font-medium text-bad transition hover:bg-bad/10"
          >
            <Bug size={13} /> Report this problem
          </button>
        </div>
      )}
    </div>
  )
}

export function Modal({ title, children, onClose, wide, required }: { title: string; children: ReactNode; onClose: () => void; wide?: boolean; required?: boolean }) {
  useEffect(() => {
    if (required) return
    const on = (e: KeyboardEvent) => e.key === 'Escape' && onClose()
    window.addEventListener('keydown', on)
    return () => window.removeEventListener('keydown', on)
  }, [required, onClose])
  return (
    <div role="dialog" aria-modal="true" aria-label={title} className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4" onClick={required ? undefined : onClose}>
      <div
        className={cx('max-h-[90vh] w-full overflow-auto rounded-2xl border border-line bg-panel p-6 shadow-2xl', wide ? 'max-w-3xl' : 'max-w-lg')}
        onClick={(e) => e.stopPropagation()}
      >
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-lg font-semibold">{title}</h2>
          {!required && (
            <button onClick={onClose} aria-label="Close" className="text-muted hover:text-text">
              <X size={18} />
            </button>
          )}
        </div>
        {children}
      </div>
    </div>
  )
}

export function Field({ label, children, hint }: { label: string; children: ReactNode; hint?: string }) {
  return (
    <label className="block">
      <span className="mb-1.5 block text-xs font-medium text-muted">{label}</span>
      {children}
      {hint && <span className="mt-1 block text-[11px] text-muted">{hint}</span>}
    </label>
  )
}

export const inputCls =
  'w-full rounded-lg border border-line bg-panel-2 px-3 py-2 text-sm text-text placeholder:text-muted/60 outline-none focus:border-accent'

export const CATEGORIES: { id: string; label: string; icon: LucideIcon }[] = [
  { id: 'chat', label: 'Chat & writing', icon: MessageSquare },
  { id: 'code', label: 'Coding', icon: Code },
  { id: 'vision', label: 'Vision & OCR', icon: Eye },
  { id: 'translate', label: 'Translation', icon: Languages },
  { id: 'speech-to-text', label: 'Speech to text', icon: AudioLines },
  { id: 'text-to-speech', label: 'Voices', icon: Sparkles },
  { id: 'music', label: 'Music', icon: Music },
  { id: 'image', label: 'Images', icon: ImageIcon },
  { id: 'image-tools', label: 'Image tools', icon: Wand2 },
  { id: 'video', label: 'Video & animation', icon: Film },
  { id: '3d', label: '3D & game assets', icon: Box },
]

export const catIcon = (id: string) => CATEGORIES.find((c) => c.id === id)?.icon ?? Sparkles

const GRADIENTS: Record<string, string> = {
  chat: 'from-[#3b2f8f] to-[#1a1f3a]',
  code: 'from-[#0f4c5c] to-[#14202b]',
  vision: 'from-[#5b3a8f] to-[#1d1830]',
  translate: 'from-[#1f5f8b] to-[#131c2b]',
  'speech-to-text': 'from-[#0f6b5c] to-[#10201d]',
  'text-to-speech': 'from-[#8a3a6b] to-[#24131f]',
  music: 'from-[#8a5a1f] to-[#241a10]',
  image: 'from-[#8b2f4f] to-[#25121b]',
  'image-tools': 'from-[#5c6b1f] to-[#1c2010]',
  video: 'from-[#7a2f2f] to-[#221111]',
  '3d': 'from-[#2f6b7a] to-[#102024]',
}

export function Cover({ model, className }: { model: Model; className?: string }) {
  const Icon = catIcon(model.category)
  // Model-card images for text/voice models are usually benchmark charts, so only visual models use them as covers.
  const visual = ['image', 'image-tools', 'video', '3d'].includes(model.category)
  const demo = model.media?.demos?.find((d) => d.type === 'image' || d.type === 'compare')
  const demoImg = demo?.type === 'compare' ? demo.after : demo?.src
  const img = demoImg ?? (visual ? model.media?.images?.[0] : undefined)
  const [broken, setBroken] = useState<string | null>(null)
  return (
    <div className={cx('relative overflow-hidden bg-gradient-to-br', GRADIENTS[model.category] ?? 'from-panel-2 to-panel', className)}>
      {img && broken !== img ? (
        <img src={img} alt="" loading="lazy" className="h-full w-full object-cover opacity-90" onError={() => setBroken(img)} />
      ) : (
        <div className="flex h-full w-full items-center justify-center">
          <Icon size={40} className="text-white/50" strokeWidth={1.4} />
        </div>
      )}
    </div>
  )
}

export function Stars({ value, onChange, size = 16 }: { value: number; onChange?: (v: number) => void; size?: number }) {
  return (
    <span className="inline-flex">
      {[1, 2, 3, 4, 5].map((i) => (
        <button key={i} type="button" disabled={!onChange} onClick={() => onChange?.(i)} className={cx(onChange && 'cursor-pointer')}>
          <svg width={size} height={size} viewBox="0 0 24 24" className={i <= Math.round(value) ? 'fill-warn' : 'fill-line'}>
            <path d="M12 2l3 7h7l-5.5 4.5L18.5 21 12 16.5 5.5 21l2-7.5L2 9h7z" />
          </svg>
        </button>
      ))}
    </span>
  )
}

export function Empty({ children }: { children: ReactNode }) {
  return <div className="rounded-xl border border-dashed border-line p-8 text-center text-sm text-muted">{children}</div>
}
