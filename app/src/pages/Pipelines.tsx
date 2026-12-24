import { ArrowDown, ArrowRight, ArrowUp, CircleCheck, Circle, Download, FileAudio, LoaderCircle, Pencil, Plus, Save, Trash2, Wand2 } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import { useApp } from '../App'
import { api, useFetch, useJob, type Job, type Pipeline, type PipelineInput } from '../api'
import { SetupDialog } from '../setup'
import { Badge, Button, Card, Field, JobBox, Modal, TierBadge, cx, inputCls } from '../ui'
import { ExportButton } from './ImageStudio'

type Step = Pipeline['steps'][number] & { model?: { app?: string; id?: string } }
type StepTypes = Record<string, { app: string | null; task?: string; tool?: string; label: string; with: Record<string, string>; out: Record<string, string> }>

const STEP_LABEL: Record<string, string> = {
  llm: 'Language model',
  image: 'Image',
  video: 'Video',
  transcribe: 'Speech → text',
  speak: 'Text → speech',
  'remove-bg': 'Remove background',
  depth: 'Depth map',
  upscale: 'Upscale 4×',
  'edit-image': 'Edit image',
  'clone-voice': 'Clone voice',
  export: 'Send to app',
}
const appsOf = (p: Pipeline, types: StepTypes) => [...new Set((p.steps as Step[]).flatMap((s) => {
  const task = types[s.uses]?.task || s.model?.app || types[s.uses]?.app
  return task ? [task] : []
}))]
const slug = (s: string) => s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 40)

export default function PipelinesPage({ openId }: { openId?: string }) {
  const { data, reload } = useFetch<{ pipelines: Pipeline[]; step_types: StepTypes }>('/api/pipelines')
  const [open, setOpen] = useState<Pipeline | null>(null)
  const [editing, setEditing] = useState<Pipeline | null>(null)
  const [task, setTask] = useState('')
  const [planning, setPlanning] = useState(false)
  const [planErr, setPlanErr] = useState<string | null>(null)
  const opened = useRef<string | undefined>(undefined)

  useEffect(() => {
    if (openId && data && opened.current !== openId) {
      opened.current = openId
      const p = data.pipelines.find((x) => x.id === openId)
      if (p) setOpen(p)
    }
  }, [openId, data])

  const plan = async () => {
    setPlanning(true)
    setPlanErr(null)
    try {
      const p = await api.post<Pipeline>('/api/pipelines/plan', { task })
      setOpen(p)
    } catch (e) {
      setPlanErr(String((e as Error).message))
    } finally {
      setPlanning(false)
    }
  }

  const blank = (): Pipeline => ({
    id: '',
    name: 'My pipeline',
    description: '',
    inputs: [{ id: 'text', type: 'text', label: 'Your text' }],
    steps: [{ id: 's1', uses: 'llm', label: 'Write', with: { prompt: '{{inputs.text}}' } }],
    check: { ready: false, steps: [] },
  })

  const mine = (data?.pipelines ?? []).filter((p) => (p as Pipeline & { user?: boolean }).user)
  const builtIn = (data?.pipelines ?? []).filter((p) => !(p as Pipeline & { user?: boolean }).user)

  return (
    <div className="mx-auto max-w-6xl px-8 py-7">
      <div className="flex items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold">Pipelines</h1>
          <p className="mb-6 text-sm text-muted">
            Chain models so one's output feeds the next. Each model loads only for its step, so long chains fit on small GPUs.
          </p>
        </div>
        <Button variant="outline" onClick={() => setEditing(blank())}>
          <Plus size={14} /> New pipeline
        </Button>
      </div>

      <Card className="mb-8 bg-gradient-to-br from-[#1d1740] to-panel p-5">
        <div className="mb-2 flex items-center gap-2 font-semibold">
          <Wand2 size={16} className="text-accent" /> Describe a task, get a pipeline
        </div>
        <div className="flex gap-3">
          <input
            className={inputCls}
            placeholder="e.g. Turn my lecture recording into Hindi notes and read them aloud"
            value={task}
            onChange={(e) => setTask(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && task.trim() && plan()}
          />
          <Button disabled={!task.trim() || planning} onClick={plan}>
            {planning ? <LoaderCircle size={15} className="animate-spin" /> : null} Plan it
          </Button>
        </div>
        <p className="mt-2 text-[11px] text-muted">
          A local chat model designs the steps; you review and edit them before anything runs. Plans are much better with a 4B+ chat model (e.g. Qwen3.5 4B or
          Gemma 4 E4B) than with tiny ones.
        </p>
        {planErr && <p className="mt-2 text-xs text-bad">{planErr}</p>}
      </Card>

      {mine.length > 0 && (
        <>
          <h2 className="mb-3 text-sm font-semibold text-muted">My pipelines</h2>
          <div className="mb-8 grid gap-4 md:grid-cols-2">
            {mine.map((p) => (
              <PipeCard key={p.id} p={p} onOpen={() => setOpen(p)} />
            ))}
          </div>
        </>
      )}
      <h2 className="mb-3 text-sm font-semibold text-muted">Ready-made</h2>
      <div className="grid gap-4 md:grid-cols-2">
        {builtIn.map((p) => (
          <PipeCard key={p.id} p={p} onOpen={() => setOpen(p)} />
        ))}
      </div>
      {open && (
        <RunDialog
          types={data?.step_types ?? {}}
          p={open}
          onEdit={() => {
            setEditing(open)
            setOpen(null)
          }}
          onClose={() => {
            setOpen(null)
            reload()
          }}
        />
      )}
      {editing && data && (
        <Editor
          initial={editing}
          types={data.step_types}
          onClose={() => setEditing(null)}
          onSaved={(p) => {
            setEditing(null)
            reload()
            setOpen(p)
          }}
        />
      )}
    </div>
  )
}

function PipeCard({ p, onOpen }: { p: Pipeline; onOpen: () => void }) {
  return (
    <Card onClick={onOpen} className="p-5">
      <div className="mb-1 flex items-center justify-between gap-2">
        <span className="font-semibold">{p.name}</span>
        <span className="flex items-center gap-1.5">
          {p.tier && <TierBadge tier={p.tier} />}
          {p.check.ready ? <Badge tone="good">Ready</Badge> : <Badge tone="accent">1-click setup</Badge>}
        </span>
      </div>
      <p className="mb-3 text-sm text-muted">{p.description}</p>
      <StepChain p={p} />
    </Card>
  )
}

function StepChain({ p, statuses }: { p: Pipeline; statuses?: Record<string, string> }) {
  return (
    <div className="flex flex-wrap items-center gap-1.5">
      {p.steps.map((s, i) => {
        const st = statuses?.[s.id]
        const chk = p.check.steps.find((c) => c.step === s.id)
        return (
          <span key={s.id} className="flex items-center gap-1.5">
            <span
              className={cx(
                'flex items-center gap-1 rounded-md border px-2 py-1 text-[11px]',
                st === 'done'
                  ? 'border-good/40 text-good'
                  : st === 'skipped'
                    ? 'border-line text-muted line-through'
                    : st === 'running'
                    ? 'border-accent text-text'
                    : chk && !chk.ready
                      ? 'border-warn/40 text-warn'
                      : 'border-line text-muted',
              )}
            >
              {st === 'done' ? <CircleCheck size={11} /> : st === 'running' ? <LoaderCircle size={11} className="animate-spin" /> : <Circle size={11} />}
              {s.label || STEP_LABEL[s.uses]}
            </span>
            {i < p.steps.length - 1 && <ArrowRight size={12} className="text-muted" />}
          </span>
        )
      })}
    </div>
  )
}

function RunDialog({ p: initial, types, onClose, onEdit }: { p: Pipeline; types: StepTypes; onClose: () => void; onEdit: () => void }) {
  const [p, setP] = useState(initial)
  // Consent always starts unticked: it is given per run, never saved as a default.
  const [inputs, setInputs] = useState<Record<string, string>>(() => Object.fromEntries(p.inputs.map((i) => [i.id, i.id === 'consent' ? '' : (i.default ?? '')])))
  const [names, setNames] = useState<Record<string, string>>({})
  const [jobId, setJobId] = useState<string | null>(null)
  const [err, setErr] = useState<string | null>(null)
  const [saved, setSaved] = useState(false)
  const [setup, setSetup] = useState(false)
  const job = useJob(jobId)
  const statuses = Object.fromEntries(((job?.meta?.steps ?? []) as { id: string; status: string }[]).map((s) => [s.id, s.status]))
  const custom = !!p.planned_by
  const user = !!(p as Pipeline & { user?: boolean }).user
  const needsConsent = p.steps.some((s) => s.uses === 'clone-voice')

  const recheck = () =>
    api
      .post<Pipeline['check']>('/api/pipelines/check', p)
      .then((check) => setP((x) => ({ ...x, check })))
      .catch((e) => setErr(String(e.message)))
  const busy = job?.status === 'running' || job?.status === 'queued'

  const run = () => {
    setErr(null)
    const body = custom || user ? { pipeline: p, inputs } : { pipeline_id: p.id, inputs }
    api
      .post<Job>('/api/pipelines/run', body)
      .then((j) => setJobId(j.id))
      .catch((e) => setErr(String(e.message)))
  }

  if (setup)
    return (
      <SetupDialog
        title={`Set up: ${p.name}`}
        apps={appsOf(p, types)}
        onClose={() => {
          setSetup(false)
          recheck()
        }}
        onReady={() => {
          setSetup(false)
          recheck()
        }}
      />
    )

  return (
    <Modal title={p.name} onClose={onClose} wide>
      <p className="mb-3 text-sm text-muted">{p.description}</p>
      {custom && <p className="mb-3 text-xs text-accent">Planned by {p.planned_by}. Check the steps before running, or customize them.</p>}
      <StepChain p={p} statuses={statuses} />
      {p.check.error && <p className="mt-3 text-sm text-bad">{p.check.error}</p>}
      {!p.check.ready && !p.check.error && (
        <div className="mt-4 flex items-center justify-between gap-3 rounded-lg border border-accent/30 bg-accent/5 p-3 text-sm">
          <div>
            <div className="font-medium">This pipeline needs {p.check.steps.filter((s) => !s.ready).length} more model(s)</div>
            <div className="text-xs text-muted">AI Store will pick the best ones for your PC and set them up.</div>
          </div>
          <Button onClick={() => setSetup(true)}>
            <Download size={14} /> Set up
          </Button>
        </div>
      )}
      <div className="mt-5 space-y-3">
        {p.inputs.map((i) => (
          <Field key={i.id} label={i.label}>
            {needsConsent && i.id === 'consent' && i.type === 'text' ? (
              <input
                type="checkbox"
                aria-label={i.label}
                checked={inputs[i.id] === 'yes'}
                onChange={(e) => setInputs((s) => ({ ...s, [i.id]: e.target.checked ? 'yes' : '' }))}
              />
            ) : i.type === 'audio' || i.type === 'image' || i.type === 'file' ? (
              <label className="flex cursor-pointer items-center gap-2 rounded-lg border border-dashed border-line p-3 text-sm text-muted hover:border-accent">
                <FileAudio size={15} /> {names[i.id] ?? 'Choose a file'}
                <input
                  type="file"
                  className="hidden"
                  accept={i.type === 'audio' ? 'audio/*,video/*' : i.type === 'image' ? 'image/*' : undefined}
                  onChange={async (e) => {
                    const f = e.target.files?.[0]
                    if (!f) return
                    try {
                      const r = await api.upload(f, f.name)
                      setInputs((s) => ({ ...s, [i.id]: r.path }))
                      setNames((s) => ({ ...s, [i.id]: f.name }))
                    } catch (er) {
                      setErr(String((er as Error).message))
                    }
                  }}
                />
              </label>
            ) : (
              <textarea
                className={cx(inputCls, 'h-20')}
                value={inputs[i.id] ?? ''}
                onChange={(e) => setInputs((s) => ({ ...s, [i.id]: e.target.value }))}
              />
            )}
          </Field>
        ))}
      </div>
      <div className="mt-5 flex flex-wrap items-center gap-2">
        <Button disabled={!p.check.ready || busy || (needsConsent && inputs.consent !== 'yes')} onClick={run}>
          Run pipeline
        </Button>
        <Button variant="outline" onClick={onEdit}>
          <Pencil size={14} /> Customize
        </Button>
        {custom && (
          <Button
            variant="outline"
            disabled={saved}
            onClick={() =>
              api
                .post('/api/pipelines/save', p)
                .then(() => setSaved(true))
                .catch((e) => setErr(String(e.message)))
            }
          >
            <Save size={14} /> {saved ? 'Saved' : 'Save pipeline'}
          </Button>
        )}
        {user && (
          <Button
            variant="danger"
            onClick={() =>
              api
                .del(`/api/pipelines/${encodeURIComponent(p.id)}`)
                .then(onClose)
                .catch((e) => setErr(String(e.message)))
            }
          >
            <Trash2 size={14} /> Delete
          </Button>
        )}
      </div>
      {err && <p className="mt-3 text-xs text-bad">{err}</p>}
      <div className="mt-4">
        <JobBox job={job} onCancel={() => job && api.post(`/api/jobs/${job.id}/cancel`)} />
      </div>
      {job?.status === 'done' && <Outputs result={job.result} />}
    </Modal>
  )
}

/** Plain step-by-step editor: no code, no JSON. */
function Editor({ initial, types, onClose, onSaved }: { initial: Pipeline; types: StepTypes; onClose: () => void; onSaved: (p: Pipeline) => void }) {
  const { models } = useApp()
  const [p, setP] = useState<Pipeline>(() => JSON.parse(JSON.stringify(initial)))
  const [focus, setFocus] = useState<{ step: number; field: string } | null>(null)
  const [check, setCheck] = useState<Pipeline['check'] | null>(null)
  const [err, setErr] = useState<string | null>(null)
  const steps = p.steps as Step[]

  useEffect(() => {
    const t = setTimeout(() => {
      api.post<Pipeline['check']>('/api/pipelines/check', p).then(setCheck).catch(() => {})
    }, 400)
    return () => clearTimeout(t)
  }, [p])

  const setStep = (i: number, s: Partial<Step>) => setP((x) => ({ ...x, steps: x.steps.map((y, j) => (j === i ? { ...y, ...s } : y)) }))
  const setWith = (i: number, k: string, v: string) => setStep(i, { with: { ...steps[i].with, [k]: v } })
  const move = (i: number, d: number) => {
    setFocus(null)
    setP((x) => {
      const a = [...x.steps]
      const [s] = a.splice(i, 1)
      a.splice(i + d, 0, s)
      return { ...x, steps: a }
    })
  }
  const addStep = (uses: string) => {
    const id = `s${Date.now().toString(36).slice(-4)}`
    const prev = steps[steps.length - 1]
    const type = types[uses]
    const main = Object.keys(type.with)[0]
    const fields = { [main]: prev ? `{{steps.${prev.id}.${Object.keys(types[prev.uses]?.out ?? { text: 1 })[0]}}}` : p.inputs[0] ? `{{inputs.${p.inputs[0].id}}}` : '' }
    if (type.task) {
      for (const [field, kind] of Object.entries(type.with)) {
        if (field === 'consent') continue
        const inp = p.inputs.find((input) => input.type === kind && input.id !== 'consent')
        const outputs = prev && types[prev.uses]?.out
        const out = Object.keys(outputs ?? {}).find((key) => outputs?.[key] === kind)
        // A voice to clone comes from the user's recording, never from an earlier synthetic voice.
        fields[field] = field === 'reference_audio' && inp ? `{{inputs.${inp.id}}}` : out && prev ? `{{steps.${prev.id}.${out}}}` : inp ? `{{inputs.${inp.id}}}` : ''
      }
    }
    setP((x) => ({ ...x, steps: [...x.steps, { id, uses, label: STEP_LABEL[uses], with: fields }] }))
  }
  const setInput = (i: number, v: Partial<PipelineInput>) => setP((x) => ({ ...x, inputs: x.inputs.map((y, j) => (j === i ? { ...y, ...v } : y)) }))

  const insert = (token: string) => {
    if (!focus || !steps[focus.step]) return
    const cur = steps[focus.step].with[focus.field] ?? ''
    setWith(focus.step, focus.field, cur ? `${cur} ${token}` : token)
  }

  const save = () => {
    setErr(null)
    const isUser = !!(p as Pipeline & { user?: boolean }).user
    const id = isUser && p.id ? p.id : `my-${slug(p.name) || 'pipeline'}-${Date.now().toString(36).slice(-4)}`
    api
      .post<Pipeline>('/api/pipelines/save', { ...p, id, output: undefined, planned_by: undefined })
      .then(onSaved)
      .catch((e) => setErr(String(e.message)))
  }

  return (
    <Modal title="Customize pipeline" onClose={onClose} wide>
      <div className="space-y-5 text-sm">
        <div className="grid gap-3 md:grid-cols-2">
          <Field label="Name">
            <input className={inputCls} value={p.name} onChange={(e) => setP({ ...p, name: e.target.value })} />
          </Field>
          <Field label="What it does">
            <input className={inputCls} value={p.description ?? ''} onChange={(e) => setP({ ...p, description: e.target.value })} />
          </Field>
        </div>

        <div>
          <div className="mb-2 flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wide text-muted">What the user gives</span>
            {steps.some((s) => s.uses === 'clone-voice') && !p.inputs.some((i) => i.id === 'consent') && (
              <button
                className="text-xs text-accent"
                onClick={() => setP((x) => ({
                  ...x, inputs: [...x.inputs, { id: 'consent', type: 'text', label: 'I own this voice or have permission to clone it' }],
                }))}
              >
                + Add voice consent
              </button>
            )}
            <button
              className="text-xs text-accent"
              onClick={() => {
                let n = p.inputs.length + 1
                while (p.inputs.some((x) => x.id === `in${n}`)) n++
                setP({ ...p, inputs: [...p.inputs, { id: `in${n}`, type: 'text', label: 'Text' }] })
              }}
            >
              + Add input
            </button>
          </div>
          <div className="space-y-2">
            {p.inputs.map((inp, i) => (
              <div key={inp.id} className="flex gap-2">
                <input className={inputCls} value={inp.label} placeholder="Label" onChange={(e) => setInput(i, { label: e.target.value })} />
                <select className={cx(inputCls, 'w-32')} value={inp.type} onChange={(e) => setInput(i, { type: e.target.value as PipelineInput['type'] })}>
                  <option value="text">Text</option>
                  <option value="audio">Audio/video</option>
                  <option value="image">Image</option>
                  <option value="file">File</option>
                </select>
                <code className="flex items-center rounded-lg bg-panel-2 px-2 text-[11px] text-muted">{inp.id}</code>
                <Button variant="ghost" onClick={() => setP({ ...p, inputs: p.inputs.filter((_, j) => j !== i) })} title="Remove">
                  <Trash2 size={14} />
                </Button>
              </div>
            ))}
          </div>
        </div>

        <div>
          <div className="mb-2 text-xs font-semibold uppercase tracking-wide text-muted">Steps (run top to bottom)</div>
          <div className="space-y-3">
            {steps.map((s, i) => {
              const t = types[s.uses]
              const chk = check?.steps.find((c) => c.step === s.id)
              const app = t?.app
              const choices = models.filter((m) => {
                const run = m.run as (typeof m.run & { tool?: string })
                return m.app === app && m.installed && (!t?.tool || run?.tool === t.tool)
              })
              const refs = [
                ...p.inputs.map((x) => ({ label: x.label, token: `{{inputs.${x.id}}}` })),
                ...steps.slice(0, i).flatMap((prev, k) =>
                  Object.keys(types[prev.uses]?.out ?? {}).map((o) => ({ label: `Step ${k + 1} ${o}`, token: `{{steps.${prev.id}.${o}}}` })),
                ),
              ]
              return (
                <Card key={s.id} className="p-4">
                  <div className="mb-3 flex items-center gap-2">
                    <span className="flex h-6 w-6 items-center justify-center rounded-full bg-accent/20 text-xs font-semibold">{i + 1}</span>
                    <select
                      className={cx(inputCls, 'w-44')}
                      value={s.uses}
                      onChange={(e) => setStep(i, { uses: e.target.value, label: STEP_LABEL[e.target.value], with: {}, model: undefined })}
                    >
                      {Object.keys(types).map((k) => (
                        <option key={k} value={k}>
                          {STEP_LABEL[k] ?? k}
                        </option>
                      ))}
                    </select>
                    <input className={inputCls} value={s.label ?? ''} placeholder="Step name" onChange={(e) => setStep(i, { label: e.target.value })} />
                    {app && (
                      <select
                        className={cx(inputCls, 'w-52')}
                        value={s.model?.id ?? ''}
                        onChange={(e) => setStep(i, { model: e.target.value ? { id: e.target.value } : undefined })}
                      >
                        <option value="">Best installed (auto)</option>
                        {choices.map((m) => (
                          <option key={m.id} value={m.id}>
                            {m.name}
                          </option>
                        ))}
                      </select>
                    )}
                    <Button variant="ghost" disabled={i === 0} onClick={() => move(i, -1)} title="Move up">
                      <ArrowUp size={14} />
                    </Button>
                    <Button variant="ghost" disabled={i === steps.length - 1} onClick={() => move(i, 1)} title="Move down">
                      <ArrowDown size={14} />
                    </Button>
                    <Button
                      variant="ghost"
                      onClick={() => {
                        setFocus(null)
                        setP({ ...p, steps: p.steps.filter((_, j) => j !== i) })
                      }}
                      title="Delete step"
                    >
                      <Trash2 size={14} />
                    </Button>
                  </div>
                  <p className="mb-2 text-[11px] text-muted">{t?.label}</p>
                  <div className="space-y-2">
                    {Object.entries(t?.with ?? {}).map(([k, hint]) => (
                      <Field key={k} label={`${k} · ${hint}`}>
                        <textarea
                          className={cx(inputCls, ['prompt', 'text', 'instruction'].includes(k) ? 'h-20' : 'h-10')}
                          value={s.with[k] ?? ''}
                          onFocus={() => setFocus({ step: i, field: k })}
                          onChange={(e) => setWith(i, k, e.target.value)}
                        />
                      </Field>
                    ))}
                  </div>
                  <div className="mt-2 flex flex-wrap items-center gap-1.5">
                    <span className="text-[11px] text-muted">Insert:</span>
                    {refs.map((r) => (
                      <button
                        key={r.token}
                        disabled={focus?.step !== i}
                        onClick={() => insert(r.token)}
                        className="rounded-md border border-line px-1.5 py-0.5 text-[11px] text-muted hover:border-accent hover:text-text disabled:opacity-40"
                        title={focus?.step === i ? r.token : 'Click a box in this step first'}
                      >
                        {r.label}
                      </button>
                    ))}
                  </div>
                  {chk && !chk.ready && <p className="mt-2 text-[11px] text-warn">No {app} model installed yet. You can set it up after saving.</p>}
                </Card>
              )
            })}
          </div>
          <div className="mt-3 flex flex-wrap gap-2">
            {Object.keys(types).map((k) => (
              <Button key={k} variant="outline" onClick={() => addStep(k)}>
                <Plus size={13} /> {STEP_LABEL[k] ?? k}
              </Button>
            ))}
          </div>
        </div>

        {check?.error && <p className="text-xs text-bad">{check.error}</p>}
        {err && <p className="text-xs text-bad">{err}</p>}
        <div className="flex justify-end gap-2">
          <Button variant="outline" onClick={onClose}>
            Cancel
          </Button>
          <Button disabled={!p.steps.length || !p.name.trim()} onClick={save}>
            <Save size={14} /> Save as my pipeline
          </Button>
        </div>
      </div>
    </Modal>
  )
}

function Outputs({ result }: { result: { steps: Record<string, any> } }) {
  return (
    <div className="mt-4 space-y-3">
      {Object.entries(result.steps).map(([id, out]) => (
        <Card key={id} className="p-3 text-sm">
          <div className="mb-1.5 text-xs font-medium text-muted">
            {id} · {out.model}
          </div>
          {out.url && out.image && <img src={out.url} alt="" className="max-h-80 rounded-lg" />}
          {out.url && out.video && <video src={out.url} controls loop className="max-h-80 rounded-lg" />}
          {out.url && out.audio && <audio controls src={out.url} className="w-full" />}
          {out.text && <p className="max-h-60 overflow-auto whitespace-pre-wrap text-[13px] leading-relaxed">{out.text}</p>}
          {out.skipped ? (
            <p className="text-xs text-muted">Skipped: {out.skipped}</p>
          ) : (
            out.path && !out.url && <p className="text-xs text-good">Exported to {out.path}</p>
          )}
          {(out.image || out.audio || out.video) && (
            <div className="mt-2">
              <ExportButton file={out.image || out.audio || out.video} />
            </div>
          )}
        </Card>
      ))}
    </div>
  )
}
