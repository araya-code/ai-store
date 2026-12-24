import { CircleCheck, Download, ShieldAlert, Sparkles } from 'lucide-react'
import { useState } from 'react'
import { useApp } from './App'
import { api, useFetch, useJob, type Job, type SetupPlan } from './api'
import { Badge, Button, Card, JobBox, LicenseBadge, Modal, VerdictBadge } from './ui'

const APP_NAME: Record<string, string> = {
  chat: 'Chat & writing',
  music: 'Music',
  image: 'Images',
  video: 'Video',
  speak: 'Text to voice',
  transcribe: 'Voice to text',
  code: 'Coding',
  translate: 'Translation',
  vision: 'Reading images',
  'voice-clone': 'Voice cloning',
  'image-tool': 'Image tools',
  'image-edit': 'Image editing',
  'remove-bg': 'Background removal',
  'depth-map': 'Depth maps',
  upscale: 'Upscaling',
  dub: 'Dubbing',
}
export const appName = (a: string) => APP_NAME[a] ?? a

/** One permission box: what will be downloaded (best models for this PC), licenses, then install it all. */
export function SetupDialog({
  title,
  apps,
  pipelineId,
  onClose,
  onReady,
}: {
  title: string
  apps?: string[]
  pipelineId?: string
  onClose: () => void
  onReady?: () => void
}) {
  const { reloadCatalog } = useApp()
  const q = pipelineId ? `pipeline_id=${encodeURIComponent(pipelineId)}` : `apps=${(apps ?? []).join(',')}`
  const plan = useFetch<SetupPlan>(`/api/setup/plan?${q}`)
  const [ok, setOk] = useState(false)
  const [jobId, setJobId] = useState<string | null>(null)
  const [err, setErr] = useState<string | null>(null)
  const job = useJob(jobId, (j) => {
    reloadCatalog()
    if (j.status === 'done') plan.reload()
  })
  const p = plan.data
  const running = job?.status === 'running' || job?.status === 'queued'
  const finished = job?.status === 'done' || p?.ready

  const start = () => {
    setErr(null)
    api
      .post<Job>('/api/setup', {
        apps: pipelineId ? null : apps,
        pipeline_id: pipelineId ?? null,
        accept_license: true,
        expect: (p?.to_install ?? []).map((i) => `${i.model_id}:${i.variant}`),
      })
      .then((j) => setJobId(j.id))
      .catch((e) => {
        setErr(String(e.message))
        plan.reload() // e.g. the pick changed: show the new one
        setOk(false)
      })
  }

  return (
    <Modal title={title} onClose={running ? () => {} : onClose} required={!!running}>
      {plan.error && !p ? (
        <div className="space-y-3 text-sm">
          <p className="text-bad">{plan.error}</p>
          <div className="flex justify-end gap-2">
            <Button variant="outline" onClick={onClose}>
              Close
            </Button>
            <Button onClick={plan.reload}>Retry</Button>
          </div>
        </div>
      ) : !p ? (
        <p className="text-sm text-muted">Checking your PC…</p>
      ) : (
        <div className="space-y-4 text-sm">
          <p className="text-muted">
            Picked for your <b className="text-text">{p.hardware.gpu ?? 'PC'}</b> ({p.hardware.vram_gb} GB). AI Store downloads each model straight from
            its authors on Hugging Face and sets everything up by itself.
          </p>
          <div className="space-y-2">
            {p.items.map((i) => (
              <Card key={i.app} className="flex items-center justify-between gap-3 p-3">
                <div className="min-w-0">
                  <div className="text-[11px] uppercase tracking-wide text-muted">{appName(i.app)}</div>
                  <div className="truncate font-medium">{i.name}</div>
                  {!i.installed && (
                    <div className="mt-1 flex flex-wrap items-center gap-1.5">
                      {i.verdict && <VerdictBadge level={i.verdict.level} />}
                      {i.license && <LicenseBadge license={i.license} />}
                      <span className="text-[11px] text-muted">{i.variant_label}</span>
                    </div>
                  )}
                </div>
                {i.installed ? (
                  <Badge tone="good">
                    <CircleCheck size={11} /> Installed
                  </Badge>
                ) : (
                  <span className="shrink-0 text-xs text-muted">{i.disk_gb} GB</span>
                )}
              </Card>
            ))}
            {p.unsupported.map((a) => (
              <Card key={a} className="p-3 text-xs text-warn">
                No {appName(a).toLowerCase()} model runs on this PC yet.
              </Card>
            ))}
          </div>

          {!finished && !p.disk_ok && (
            <p className="rounded-lg border border-bad/30 bg-bad/5 p-3 text-xs text-bad">
              Not enough free disk space: this needs {p.total_gb.toFixed(1)} GB and {p.disk_free_gb} GB is free.
            </p>
          )}
          {!finished && p.to_install.length > 0 && (
            <>
              <div className="flex items-center justify-between rounded-lg bg-panel-2 px-3 py-2 text-xs">
                <span className="flex items-center gap-1.5 text-muted">
                  <Download size={13} /> Total download
                </span>
                <b>{p.total_gb.toFixed(1)} GB</b>
              </div>
              {p.non_commercial.length > 0 && (
                <div className="flex gap-2 rounded-lg border border-warn/30 bg-warn/5 p-3 text-xs text-warn">
                  <ShieldAlert size={15} className="shrink-0" />
                  <span>Not for commercial use: {p.non_commercial.join(', ')}. Personal use only.</span>
                </div>
              )}
              <label className="flex items-start gap-2 text-xs text-muted">
                <input type="checkbox" className="mt-0.5" checked={ok} onChange={(e) => setOk(e.target.checked)} />
                I accept these models' licenses (shown on each model's page) and the AI Store disclaimer.
              </label>
            </>
          )}

          {err && <p className="text-xs text-bad">{err}</p>}
          <JobBox job={job} onCancel={() => job && api.post(`/api/jobs/${job.id}/cancel`)} />
          {job?.meta?.current && running && (
            <p className="text-[11px] text-muted">
              Model {job.meta.current.index} of {job.meta.current.count}: {job.meta.current.name}
            </p>
          )}

          <div className="flex justify-end gap-2 pt-1">
            {finished ? (
              <Button onClick={() => (onReady ? onReady() : onClose())}>
                <Sparkles size={14} /> Start
              </Button>
            ) : (
              <>
                <Button variant="outline" disabled={running} onClick={onClose}>
                  Not now
                </Button>
                <Button disabled={!ok || running || !p.to_install.length || !p.disk_ok} onClick={start}>
                  <Download size={14} /> Set up ({p.total_gb.toFixed(1)} GB)
                </Button>
              </>
            )}
          </div>
        </div>
      )}
    </Modal>
  )
}

/** Shown inside a studio when nothing for its task is installed yet. */
export function NeedsSetup({ app, what }: { app: string; what: string }) {
  const { go } = useApp()
  const [open, setOpen] = useState(false)
  return (
    <div className="mx-auto max-w-xl p-10">
      <Card className="p-8 text-center">
        <Sparkles className="mx-auto mb-3 text-accent" />
        <h2 className="mb-1 text-lg font-semibold">Set up {what}</h2>
        <p className="mb-5 text-sm text-muted">
          One click: AI Store picks the best model for your PC, downloads it and gets everything ready.
        </p>
        <div className="flex justify-center gap-2">
          <Button onClick={() => setOpen(true)}>
            <Download size={14} /> Set up {what}
          </Button>
          <Button variant="outline" onClick={() => go({ page: 'store' })}>
            Choose a model myself
          </Button>
        </div>
      </Card>
      {open && <SetupDialog title={`Set up ${what}`} apps={[app]} onClose={() => setOpen(false)} onReady={() => setOpen(false)} />}
    </div>
  )
}
