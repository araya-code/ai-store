import { FolderOpen, HardDrive, House, Play, Sparkles, Trash2 } from 'lucide-react'
import { useState } from 'react'
import { useApp } from '../App'
import { api, gb, useFetch, type Model } from '../api'
import { Badge, Button, CATEGORIES, Card, Cover, Empty, Modal, TierBadge, catIcon } from '../ui'

interface Runtime {
  id: string
  label: string
  kind: string
  installed: boolean
  backend?: string
  version?: string
  license?: string
}

function openRoute(m: Model) {
  if (m.app === 'chat') return { page: 'chat', id: m.id }
  if (m.app === 'image') return { page: 'image' }
  if (m.app === 'video') return { page: 'video' }
  if (m.app === 'voice-clone') return { page: 'voice', id: 'clone' }
  if (m.app === 'image-tool') return { page: 'image-tools', id: (m.run as { tool?: string } | undefined)?.tool }
  if (m.app === 'image-edit') return { page: 'image', id: 'edit' }
  if (m.app === 'speak') return { page: 'voice', id: 'speak' }
  if (m.app === 'transcribe') return { page: 'voice' }
  return { page: 'library' }
}

const categoryLabel = (id: string) => CATEGORIES.find((c) => c.id === id)?.label ?? id

export default function LibraryPage() {
  const { models, go, hw, reloadCatalog } = useApp()
  const runtimes = useFetch<Runtime[]>('/api/runtimes')
  const [confirmModel, setConfirmModel] = useState<Model | null>(null)
  const [removing, setRemoving] = useState(false)
  const [removeErr, setRemoveErr] = useState<string | null>(null)

  const mine = models.filter((m) => m.installed)
  const totalBytes = mine.reduce((s, m) => s + (m.installed?.bytes ?? 0), 0)
  const usedGb = totalBytes / 1e9
  const freeGb = hw?.disk_free_gb
  const usedPct = freeGb !== undefined && usedGb + freeGb > 0 ? Math.min(100, Math.max(usedGb > 0 ? 2 : 0, (usedGb / (usedGb + freeGb)) * 100)) : 0

  const grouped = (() => {
    const byCat = new Map<string, Model[]>()
    for (const m of mine) {
      const key = m.category || m.app || 'other'
      const list = byCat.get(key) ?? []
      list.push(m)
      byCat.set(key, list)
    }
    const order = CATEGORIES.map((c) => c.id)
    return Array.from(byCat.entries()).sort(([a], [b]) => {
      const ia = order.indexOf(a)
      const ib = order.indexOf(b)
      if (ia !== -1 && ib !== -1) return ia - ib
      if (ia !== -1) return -1
      if (ib !== -1) return 1
      return a.localeCompare(b)
    })
  })()

  const handleUninstall = async () => {
    if (!confirmModel) return
    setRemoving(true)
    setRemoveErr(null)
    try {
      await api.del(`/api/models/${confirmModel.id}`)
      reloadCatalog()
      setConfirmModel(null)
    } catch (e) {
      setRemoveErr(String((e as Error).message || e))
    } finally {
      setRemoving(false)
    }
  }

  return (
    <div className="mx-auto max-w-6xl px-8 py-7">
      <div className="mb-6 flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold">My models</h1>
          <p className="text-sm text-muted">
            {mine.length} installed · {gb(totalBytes)} on disk
          </p>
        </div>
        <Button variant="outline" onClick={() => go({ page: 'store' })}>
          Browse the store
        </Button>
      </div>

      <Card className="mb-7 p-4">
        <div className="mb-2 flex flex-wrap items-center justify-between gap-2 text-xs">
          <span className="flex items-center gap-1.5 font-medium text-text">
            <HardDrive size={14} className="text-accent" />
            Disk usage
          </span>
          <span className="text-muted">
            <b className="text-text">{gb(totalBytes)}</b> used by {mine.length} {mine.length === 1 ? 'model' : 'models'}
            {freeGb !== undefined ? ` · ${freeGb.toFixed(1)} GB free on disk` : ''}
          </span>
        </div>
        <div className="h-2 w-full overflow-hidden rounded-full bg-panel-2">
          <div
            className="h-full rounded-full bg-gradient-to-r from-accent to-accent-2 transition-all"
            style={{ width: `${freeGb !== undefined ? usedPct : mine.length > 0 ? 100 : 0}%` }}
          />
        </div>
      </Card>

      {mine.length === 0 ? (
        <Empty>
          <Sparkles className="mx-auto mb-3 text-accent" size={24} />
          <p className="mb-4 text-sm text-text">No models installed yet. Pick a task on Home to get started in one click.</p>
          <div className="flex justify-center gap-2">
            <Button onClick={() => go({ page: 'home' })}>
              <House size={14} /> Go to Home
            </Button>
            <Button variant="outline" onClick={() => go({ page: 'store' })}>
              Browse the store
            </Button>
          </div>
        </Empty>
      ) : (
        <div className="space-y-7">
          {grouped.map(([cat, list]) => {
            const Icon = catIcon(cat)
            return (
              <section key={cat}>
                <h2 className="mb-3 flex items-center gap-2 text-sm font-semibold text-muted">
                  <Icon size={15} className="text-accent" />
                  <span>{categoryLabel(cat)}</span>
                  <span className="text-xs font-normal">({list.length})</span>
                </h2>
                <div className="grid gap-3 md:grid-cols-2">
                  {list.map((m) => (
                    <Card key={m.id} className="flex items-center gap-4 p-3">
                      <Cover model={m} className="h-16 w-16 shrink-0 rounded-lg" />
                      <div className="min-w-0 flex-1">
                        <button className="block max-w-full truncate text-left font-semibold hover:underline" onClick={() => go({ page: 'model', id: m.id })}>
                          {m.name}
                        </button>
                        <div className="mt-1 flex flex-wrap items-center gap-1.5 text-xs text-muted">
                          <TierBadge tier={m.variants.find((v) => v.id === m.installed!.variant)?.tier ?? 'eco'} />
                          <span>
                            {m.installed!.variant} · {gb(m.installed!.bytes)}
                          </span>
                        </div>
                      </div>
                      <div className="flex shrink-0 items-center gap-2">
                        <Button onClick={() => go(openRoute(m))}>
                          <Play size={14} /> Open
                        </Button>
                        <Button
                          variant="ghost"
                          title={`Remove ${m.name}`}
                          onClick={() => {
                            setRemoveErr(null)
                            setConfirmModel(m)
                          }}
                        >
                          <Trash2 size={14} className="text-muted hover:text-bad" />
                        </Button>
                      </div>
                    </Card>
                  ))}
                </div>
              </section>
            )
          })}
        </div>
      )}

      <h2 className="mb-3 mt-10 font-semibold">Engines</h2>
      <p className="mb-3 text-sm text-muted">Open-source runtimes AI Store set up for your hardware. Downloaded once, shared by all models.</p>
      <div className="grid gap-3 md:grid-cols-3">
        {runtimes.data?.map((r) => (
          <Card key={r.id} className="p-4 text-sm">
            <div className="flex items-center justify-between">
              <span className="font-medium">{r.label}</span>
              {r.installed ? <Badge tone="good">Ready</Badge> : <Badge>Not needed yet</Badge>}
            </div>
            <div className="mt-1 text-xs text-muted">
              {r.kind === 'native' ? 'Prebuilt binary' : 'Isolated Python environment'}
              {r.backend ? ` · ${r.backend}` : ''}
              {r.version ? ` · ${r.version}` : ''}
            </div>
          </Card>
        ))}
      </div>
      <p className="mt-6 flex items-center gap-1.5 text-xs text-muted">
        <FolderOpen size={13} /> Files live in %LOCALAPPDATA%\AIStore (models, runtimes, envs, outputs).
      </p>

      {confirmModel && (
        <Modal title={`Remove ${confirmModel.name}?`} onClose={() => !removing && setConfirmModel(null)} required={removing}>
          <div className="space-y-4 text-sm">
            <p className="text-muted">
              This will delete <b className="text-text">{confirmModel.name}</b> ({gb(confirmModel.installed?.bytes ?? 0)}) from your PC. You can download it again
              anytime.
            </p>
            {removeErr && <p className="text-xs text-bad">{removeErr}</p>}
            <div className="flex justify-end gap-2">
              <Button variant="outline" disabled={removing} onClick={() => setConfirmModel(null)}>
                Cancel
              </Button>
              <Button variant="danger" disabled={removing} onClick={handleUninstall}>
                <Trash2 size={14} /> {removing ? 'Removing…' : 'Remove'}
              </Button>
            </div>
          </div>
        </Modal>
      )}
    </div>
  )
}
