import { ArrowLeft, Download, ExternalLink, HardDrive, Heart, Lock, Play, ShieldAlert, Trash2 } from 'lucide-react'
import { useState } from 'react'
import { useApp } from '../App'
import { api, gb, useFetch, useJob, type Job, type Model, type Variant, type Demo } from '../api'
import { buildModelReviewUrl, openExternalUrl } from '../report'
import { Badge, Button, Card, Cover, Field, JobBox, LicenseBadge, Modal, Stars, TierBadge, VerdictBadge, catIcon, cx, inputCls } from '../ui'

export function openRoute(m: Model) {
  if (m.app === 'chat') return { page: 'chat', id: m.id }
  if (m.app === 'image') return { page: 'image' }
  if (m.app === 'video') return { page: 'video' }
  if (m.app === 'voice-clone') return { page: 'voice', id: 'clone' }
  if (m.app === 'image-tool') return { page: 'image-tools', id: (m.run as { tool?: string } | undefined)?.tool }
  if (m.app === 'music') return { page: 'music' }
  if (m.app === 'image-edit') return { page: 'image', id: 'edit' }
  if (m.app === 'speak') return { page: 'voice', id: 'speak' }
  if (m.app === 'transcribe' || m.app === 'speak') return { page: 'voice' }
  return { page: 'library' }
}

interface Review {
  stars: number
  text: string
  name: string
  at: number
  gpu?: string
  vram_gb?: number
  variant?: string
}

export default function ModelPage({ id }: { id: string }) {
  const { models, go, reloadCatalog } = useApp()
  const m = models.find((x) => x.id === id)
  const [installing, setInstalling] = useState(false)
  const [jobId, setJobId] = useState<string | null>(null)
  const job = useJob(jobId, () => reloadCatalog())
  const [shot, setShot] = useState(0)

  if (!m) return <div className="p-10 text-muted">{models.length ? 'This model is not in the catalog.' : 'Loading…'}</div>
  const Icon = catIcon(m.category)
  const busy = job && (job.status === 'running' || job.status === 'queued')
  const visual = ['image', 'image-tools', 'video', '3d'].includes(m.category)
  const images = visual ? (m.media?.images ?? []) : []

  return (
    <div className="mx-auto max-w-6xl px-8 py-7">
      <button onClick={() => go({ page: 'store' })} className="mb-5 flex items-center gap-1.5 text-sm text-muted hover:text-text">
        <ArrowLeft size={15} /> Store
      </button>
      <div className="flex flex-col gap-6 md:flex-row">
        <Cover model={{ ...m, media: { images: [] } }} className="h-28 w-28 shrink-0 rounded-2xl" />
        <div className="min-w-0 flex-1">
          <div className="flex items-center gap-2 text-xs text-muted">
            <Icon size={13} /> {m.category} · {m.publisher}
          </div>
          <h1 className="mt-1 text-3xl font-semibold">{m.name}</h1>
          <p className="mt-2 max-w-3xl text-[15px] text-muted">{m.summary}</p>
          <div className="mt-3 flex flex-wrap items-center gap-2">
            <VerdictBadge level={m.verdict.level} long={m.verdict.text} />
            <LicenseBadge license={m.license} />
            {m.gated && (
              <Badge tone="warn">
                <Lock size={11} /> Needs Hugging Face login
              </Badge>
            )}
            {m.status !== 'V' && <Badge tone="warn">Details partly verified</Badge>}
            {m.stats && (
              <span className="flex items-center gap-1 text-xs text-muted">
                <Heart size={12} /> {m.stats.likes.toLocaleString()} · <Download size={12} /> {m.stats.downloads.toLocaleString()}/month
              </span>
            )}
            {m.rating.avg && (
              <span className="flex items-center gap-1 text-xs text-muted">
                <Stars value={m.rating.avg} size={12} /> {m.rating.avg} ({m.rating.count})
              </span>
            )}
          </div>
        </div>
        <div className="flex shrink-0 flex-col gap-2 md:w-56">
          {m.installed ? (
            <>
              <Button onClick={() => go(openRoute(m))}>
                <Play size={15} /> Open
              </Button>
              <Button
                variant="danger"
                onClick={async () => {
                  if (!confirm(`Remove ${m.name} and its downloaded files?`)) return
                  await api.del(`/api/models/${m.id}`)
                  reloadCatalog()
                }}
              >
                <Trash2 size={15} /> Remove
              </Button>
              <div className="text-center text-[11px] text-muted">
                {m.installed.variant} · {gb(m.installed.bytes)} · {m.installed.backend}
              </div>
            </>
          ) : m.available ? (
            <Button disabled={!!busy} onClick={() => setInstalling(true)}>
              <Download size={15} /> {busy ? 'Installing…' : 'Install'}
            </Button>
          ) : (
            <Button disabled variant="outline">
              {m.needs_newer_app ? 'Needs a newer AI Store' : 'Coming soon'}
            </Button>
          )}
          <a href={m.homepage} target="_blank" rel="noreferrer" className="flex items-center justify-center gap-1.5 text-xs text-muted hover:text-text">
            View on Hugging Face <ExternalLink size={12} />
          </a>
        </div>
      </div>

      {job && (
        <div className="mt-5">
          <JobBox job={job} onCancel={() => api.post(`/api/jobs/${job.id}/cancel`)} />
        </div>
      )}

      {(m.media?.demos?.length ?? 0) > 0 && <Demos demos={m.media!.demos!} />}

      {images.length > 0 && !(m.media?.demos ?? []).some((d) => d.type === 'image') && (
        <div className="mt-7">
          <div className="overflow-hidden rounded-xl border border-line bg-black">
            <img src={images[shot]} alt="" className="mx-auto max-h-[420px] object-contain" />
          </div>
          {images.length > 1 && (
            <div className="mt-2 flex gap-2">
              {images.map((src, i) => (
                <button key={src} onClick={() => setShot(i)} className={cx('h-16 w-24 overflow-hidden rounded-lg border', i === shot ? 'border-accent' : 'border-line')}>
                  <img src={src} alt="" className="h-full w-full object-cover" />
                </button>
              ))}
            </div>
          )}
          <p className="mt-1.5 text-[11px] text-muted">Sample images from the model's Hugging Face page.</p>
        </div>
      )}

      <div className="mt-8 grid gap-6 lg:grid-cols-3">
        <div className="space-y-6 lg:col-span-2">
          <section>
            <h2 className="mb-2 font-semibold">About</h2>
            <p className="text-sm leading-relaxed text-muted">{m.description}</p>
            <div className="mt-3 flex flex-wrap gap-1.5">
              {m.tags.map((t) => (
                <Badge key={t}>{t}</Badge>
              ))}
            </div>
          </section>
          <section>
            <h2 className="mb-2 font-semibold">Versions for each PC</h2>
            <Card className="divide-y divide-line">
              {m.variants.map((v) => (
                <div key={v.id} className="flex items-center gap-3 px-4 py-3 text-sm">
                  <TierBadge tier={v.tier} />
                  <div className="flex-1">
                    <div className="font-medium">
                      {v.label} {m.recommended_variant === v.id && <span className="ml-1 text-xs text-good">· best for your PC</span>}
                    </div>
                    <div className="text-xs text-muted">
                      {v.vram_gb ? `${v.vram_gb} GB VRAM` : 'CPU'} · {v.ram_gb} GB RAM{v.disk_gb ? ` · ${v.disk_gb} GB download` : ''}
                    </div>
                  </div>
                  <VerdictBadge level={v.verdict.level} />
                </div>
              ))}
            </Card>
          </section>
          <Reviews m={m} />
        </div>
        <div className="space-y-4">
          <LicenseBox m={m} />
          <Card className="p-4 text-sm">
            <h3 className="mb-2 font-semibold">How it runs</h3>
            <dl className="space-y-1.5 text-xs text-muted">
              <div className="flex justify-between">
                <dt>Engine</dt>
                <dd className="text-text">{{ llamacpp: 'llama.cpp', sdcpp: 'stable-diffusion.cpp', speech: 'sherpa-onnx / faster-whisper' }[m.runtime] ?? m.runtime}</dd>
              </div>
              <div className="flex justify-between">
                <dt>Works offline</dt>
                <dd className="text-text">Yes, after download</dd>
              </div>
              <div className="flex justify-between">
                <dt>Source</dt>
                <dd className="truncate pl-3 text-text">{m.homepage.replace('https://huggingface.co/', '')}</dd>
              </div>
            </dl>
          </Card>
        </div>
      </div>
      {installing && (
        <InstallDialog
          m={m}
          onClose={() => setInstalling(false)}
          onStarted={(j) => {
            setJobId(j.id)
            setInstalling(false)
          }}
        />
      )}
    </div>
  )
}

function LicenseBox({ m }: { m: Model }) {
  const nc = m.license.commercial === 'no'
  const cond = m.license.commercial === 'conditional'
  return (
    <Card className={cx('p-4 text-sm', nc && 'border-bad/40', cond && 'border-warn/40')}>
      <h3 className="mb-2 flex items-center gap-2 font-semibold">
        <ShieldAlert size={15} className={nc ? 'text-bad' : cond ? 'text-warn' : 'text-good'} /> License
      </h3>
      <p className="text-xs text-muted">
        <b className="text-text">{m.license.id}</b>.{' '}
        {nc
          ? 'Personal and research use only. You may not use this model or its outputs commercially.'
          : cond
            ? 'Commercial use is allowed only under the conditions below.'
            : 'Commercial use is allowed under this license.'}
      </p>
      {m.license.note && <p className="mt-2 text-xs text-warn">{m.license.note}</p>}
      <p className="mt-2 text-[11px] text-muted">Always read the full license on the model's Hugging Face page. AI Store only links to it.</p>
    </Card>
  )
}

function InstallDialog({ m, onClose, onStarted }: { m: Model; onClose: () => void; onStarted: (j: Job) => void }) {
  const { hw } = useApp()
  const [variant, setVariant] = useState<string>(m.recommended_variant ?? m.variants[0]?.id ?? '')
  const [ok, setOk] = useState(false)
  const [err, setErr] = useState<string | null>(null)
  const v = m.variants.find((x) => x.id === variant) as Variant
  const runtime = { llamacpp: 'llama.cpp engine (~30 MB)', sdcpp: 'stable-diffusion.cpp engine (~35 MB)', speech: 'Speech environment: Python + sherpa-onnx + faster-whisper (~300 MB, one time)' }[m.runtime]
  return (
    <Modal title={`Install ${m.name}`} onClose={onClose}>
      <div className="space-y-4 text-sm">
        <Field label="Version">
          <select className={inputCls} value={variant} onChange={(e) => setVariant(e.target.value)}>
            {m.variants.map((x) => (
              <option key={x.id} value={x.id}>
                {x.label} · {x.tier} · {x.verdict.text}
                {m.recommended_variant === x.id ? ' (recommended)' : ''}
              </option>
            ))}
          </select>
        </Field>
        <div className="rounded-lg border border-line bg-panel-2 p-3 text-xs text-muted">
          <div className="mb-1 font-medium text-text">AI Store will:</div>
          <ol className="list-decimal space-y-1 pl-4">
            <li>Set up the {runtime} for your {hw?.backend.toUpperCase()} hardware, if it is not installed yet.</li>
            <li>
              Download {v.disk_gb ? `${v.disk_gb} GB` : 'the model files'} directly from Hugging Face ({m.homepage.replace('https://huggingface.co/', '')}).
            </li>
            <li>Keep everything in your AI Store folder. Nothing runs in the cloud.</li>
          </ol>
          <div className="mt-2 flex items-center gap-1.5">
            <HardDrive size={12} /> {hw?.disk_free_gb} GB free
          </div>
        </div>
        {v.verdict.level === 'slow' && <p className="text-xs text-warn">This version is bigger than your graphics memory; it will run partly on the CPU and be slower.</p>}
        {v.verdict.level === 'no' && <p className="text-xs text-bad">This version probably will not run on this PC.</p>}
        {m.gated && <p className="text-xs text-warn">This model is gated: add your Hugging Face token in Settings and accept its terms on Hugging Face first.</p>}
        <label className="flex items-start gap-2 text-xs">
          <input type="checkbox" className="mt-0.5" checked={ok} onChange={(e) => setOk(e.target.checked)} />
          <span>
            I accept the model's license (<b>{m.license.id}</b>
            {m.license.commercial === 'no' ? ', non-commercial' : ''}) and understand AI Store only links to it and takes no responsibility for its use.
          </span>
        </label>
        {err && <p className="text-xs text-bad">{err}</p>}
        <div className="flex justify-end gap-2">
          <Button variant="ghost" onClick={onClose}>
            Cancel
          </Button>
          <Button
            disabled={!ok}
            onClick={() =>
              api
                .post<Job>(`/api/models/${m.id}/install`, { variant, accept_license: true })
                .then(onStarted)
                .catch((e) => setErr(String(e.message)))
            }
          >
            <Download size={15} /> Install
          </Button>
        </div>
      </div>
    </Modal>
  )
}

function Reviews({ m }: { m: Model }) {
  const { hw, reloadCatalog } = useApp()
  const { data, reload } = useFetch<Review[]>(`/api/models/${m.id}/reviews`)
  const [stars, setStars] = useState(0)
  const [text, setText] = useState('')
  return (
    <section>
      <h2 className="mb-2 font-semibold">Reviews</h2>
      {m.installed && (
        <Card className="mb-3 space-y-2 p-4">
          <div className="flex items-center gap-3 text-sm">
            Your rating <Stars value={stars} onChange={setStars} size={18} />
          </div>
          <textarea className={cx(inputCls, 'h-20')} placeholder="How well did it work on your PC?" value={text} onChange={(e) => setText(e.target.value)} />
          <div className="flex justify-end gap-2">
            <Button
              variant="outline"
              disabled={!stars || !text.trim()}
              title={!text.trim() ? 'Write a few words first' : undefined}
              onClick={() => void openExternalUrl(buildModelReviewUrl({ model: m, stars, review: text, hw }))}
            >
              <ExternalLink size={14} /> Share on GitHub
            </Button>
            <Button
              disabled={!stars}
              onClick={async () => {
                await api.post(`/api/models/${m.id}/reviews`, { stars, text })
                setStars(0)
                setText('')
                reload()
                reloadCatalog()
              }}
            >
              Post review
            </Button>
          </div>
        </Card>
      )}
      {data?.length ? (
        <div className="space-y-2">
          {data.map((r, i) => (
            <Card key={i} className="p-3 text-sm">
              <div className="flex items-center justify-between gap-2">
                <Stars value={r.stars} size={13} />
                <div className="flex items-center gap-3">
                  <span className="text-[11px] text-muted">
                    {r.gpu ?? 'CPU'} {r.vram_gb ? `· ${r.vram_gb} GB` : ''} {r.variant ? `· ${r.variant}` : ''} · {new Date(r.at * 1000).toLocaleDateString()}
                  </span>
                  <button
                    type="button"
                    onClick={() => void openExternalUrl(buildModelReviewUrl({ model: m, stars: r.stars, review: r.text, hw }))}
                    className="inline-flex items-center gap-1 text-[11px] text-muted hover:text-text"
                  >
                    <ExternalLink size={11} /> Share on GitHub
                  </button>
                </div>
              </div>
              {r.text && <p className="mt-1.5 text-muted">{r.text}</p>}
            </Card>
          ))}
        </div>
      ) : (
        <p className="text-sm text-muted">{m.installed ? 'No reviews yet. Be the first.' : 'Install the model to review it.'}</p>
      )}
      <p className="mt-2 text-[11px] text-muted">Reviews are stored on this PC and include your GPU, so they say how the model runs on real hardware.</p>
    </section>
  )
}

function Demos({ demos }: { demos: Demo[] }) {
  const [i, setI] = useState(0)
  const visual = demos.filter((d) => d.type === 'image' || d.type === 'video' || d.type === 'compare')
  const audio = demos.filter((d) => d.type === 'audio' || d.type === 'audio-pair')
  const text = demos.filter((d) => d.type === 'text')
  const cur = visual[i]
  return (
    <div className="mt-7 space-y-3">
      <h2 className="font-semibold">Demos</h2>
      {cur && (
        <div>
          <div className="overflow-hidden rounded-xl border border-line bg-black">
            {cur.type === 'compare' ? (
              <div className="grid grid-cols-2 gap-1">
                <div><div className="p-1 text-xs text-white">Before</div><img src={cur.before} alt="Before" className="w-full object-contain" /></div>
                <div><div className="p-1 text-xs text-white">After</div><img src={cur.after} alt="After" className="w-full object-contain" style={{ backgroundColor: '#ddd', backgroundImage: 'conic-gradient(#aaa 25%, transparent 0 50%, #aaa 0 75%, transparent 0)', backgroundSize: '20px 20px' }} /></div>
              </div>
            ) : cur.type === 'video' ? (
              <video key={cur.src} src={cur.src} controls autoPlay loop muted className="mx-auto max-h-[440px]" />
            ) : (
              <img src={cur.src} alt={cur.prompt} className="mx-auto max-h-[440px] object-contain" />
            )}
          </div>
          {visual.length > 1 && (
            <div className="mt-2 flex gap-2">
              {visual.map((d, k) => (
                <button key={d.src ?? d.after ?? k} onClick={() => setI(k)} className={cx('h-16 w-24 overflow-hidden rounded-lg border', k === i ? 'border-accent' : 'border-line')}>
                  {d.type === 'video' ? <video src={d.src} muted className="h-full w-full object-cover" /> : <img src={d.type === 'compare' ? d.after : d.src} alt="" className="h-full w-full object-cover" />}
                </button>
              ))}
            </div>
          )}
          <p className="mt-1.5 text-xs text-muted">
            <b className="text-text">{cur.caption}</b>
            {cur.prompt && <> · “{cur.prompt}”</>}
          </p>
        </div>
      )}
      {audio.length > 0 && (
        <div className="grid gap-2 md:grid-cols-2">
          {audio.map((d) => (
            <Card key={d.src} className="p-3">
              <div className="mb-1 text-xs font-medium">{d.caption}</div>
              {d.prompt && <p className="mb-2 text-xs text-muted">“{d.prompt}”</p>}
              {d.type === 'audio-pair' && <><div className="text-xs text-muted">Reference</div><audio controls src={d.ref_src} className="w-full" /><div className="text-xs text-muted">Result</div></>}
              <audio controls src={d.src} className="w-full" />
            </Card>
          ))}
        </div>
      )}
      {text.map((d, k) => (
        <Card key={k} className="p-3 text-sm">
          <div className="mb-1 text-xs text-muted">{d.prompt}</div>
          <p className="whitespace-pre-wrap text-[13px] leading-relaxed">{d.output}</p>
        </Card>
      ))}
      <p className="text-[11px] text-muted">{demos[0]?.made_on ?? 'Made with AI Store'}. Generated offline with this model, not edited.</p>
    </div>
  )
}
