import { Check, Copy, Plus, Trash2 } from 'lucide-react'
import { useState } from 'react'
import { useApp } from '../App'
import { api, type Settings } from '../api'
import { Badge, Button, Card, Field, inputCls } from '../ui'

function Snippet({ title, code }: { title: string; code: string }) {
  const [done, setDone] = useState(false)
  return (
    <div>
      <div className="mb-1 flex items-center justify-between text-xs text-muted">
        {title}
        <button
          className="flex items-center gap-1 hover:text-text"
          onClick={() => navigator.clipboard.writeText(code).then(() => (setDone(true), setTimeout(() => setDone(false), 1500)))}
        >
          {done ? <Check size={12} /> : <Copy size={12} />} Copy
        </button>
      </div>
      <pre className="overflow-auto rounded-lg border border-line bg-panel-2 p-3 text-[11px] leading-relaxed">{code}</pre>
    </div>
  )
}

function Updates() {
  const { update, setUpdate, reloadCatalog } = useApp()
  const [busy, setBusy] = useState(false)
  const [message, setMessage] = useState('')

  async function run(action: 'check' | 'update' | 'reset') {
    setBusy(true)
    setMessage('')
    try {
      if (action === 'check') {
        const info = await api.checkUpdates(true)
        setUpdate(info)
        if (!info.error && !info.update_available) setMessage('AI Store is up to date.')
      } else {
        if (action === 'reset') {
          await api.resetCatalog()
          setMessage('Using the built-in list.')
        } else {
          const { added, message } = await api.updateCatalog()
          setMessage(message ?? `${added.length} new ${added.length === 1 ? 'model' : 'models'}`)
        }
        reloadCatalog()
      }
    } catch (error) {
      setMessage(error instanceof Error ? error.message : String(error))
    } finally {
      setBusy(false)
    }
  }

  return (
    <Card className="space-y-3 p-5">
      <h2 className="font-semibold">Updates</h2>
      <p className="text-sm text-muted">
        Current version {update?.current_version ?? '—'}
        {update?.update_available && update.url && (
          <a className="ml-3 text-text underline" href={update.url} target="_blank" rel="noreferrer">Download AI Store {update.latest_version}</a>
        )}
      </p>
      {update?.error && <p className="text-xs text-muted">Couldn’t check for updates. {update.error}</p>}
      <div className="flex flex-wrap items-center gap-3">
        <Button disabled={busy} onClick={() => run('check')}>Check for updates</Button>
        <Button disabled={busy} onClick={() => run('update')}>Update model list</Button>
        <button disabled={busy} className="text-xs text-muted underline hover:text-text" onClick={() => run('reset')}>Use the built-in list</button>
      </div>
      <p role="status" className="text-sm text-muted empty:hidden">{busy ? 'Please wait…' : message}</p>
    </Card>
  )
}

export default function SettingsPage() {
  const { settings, reloadSettings, hw } = useApp()
  const [token, setToken] = useState('')
  const [target, setTarget] = useState<Settings['export_targets'][number]>({ name: '', kind: 'unity', path: '' })
  if (!settings) return null
  const ENGINE_DIR = settings.engine_dir

  const save = (u: Partial<Settings> & { hf_token?: string | null }) => api.post('/api/settings', u).then(reloadSettings)
  const [mcpCmd, ...mcpArgs] = settings.mcp_command ?? ['uv', 'run', '--project', ENGINE_DIR, 'aistore-engine', 'mcp']
  const quote = (a: string) => (/[\s"]/.test(a) ? `"${a}"` : a)
  const mcpJson = JSON.stringify(
    { mcpServers: { 'ai-store': { command: mcpCmd, args: mcpArgs } } },
    null,
    2,
  )

  return (
    <div className="mx-auto max-w-4xl space-y-6 px-8 py-7">
      <h1 className="text-2xl font-semibold">Settings</h1>
      <Updates />

      <Card className="space-y-3 p-5">
        <h2 className="font-semibold">Hugging Face account</h2>
        <p className="text-sm text-muted">
          Only needed for gated models (e.g. pyannote, FLUX 3 Klein). Create a free <b>read</b> token at huggingface.co/settings/tokens. It is stored on this
          PC only.
        </p>
        <div className="flex items-center gap-3">
          <input className={inputCls} type="password" placeholder={settings.hf_token_set ? 'Token saved' : 'hf_…'} value={token} onChange={(e) => setToken(e.target.value)} />
          <Button disabled={!token} onClick={() => save({ hf_token: token }).then(() => setToken(''))}>
            Save
          </Button>
          {settings.hf_token_set && (
            <Button variant="ghost" onClick={() => save({ hf_token: null })}>
              Remove
            </Button>
          )}
        </div>
      </Card>

      <Card className="space-y-3 p-5">
        <h2 className="font-semibold">Send results to your apps</h2>
        <p className="text-sm text-muted">
          Images, audio and subtitles can go straight into a project. Unity files land in <code>Assets/AIStore/…</code> and import automatically; Godot files in{' '}
          <code>res://ai_store/…</code>.
        </p>
        {settings.export_targets.map((t, i) => (
          <div key={i} className="flex items-center gap-3 rounded-lg border border-line px-3 py-2 text-sm">
            <Badge tone="accent">{t.kind}</Badge>
            <span className="font-medium">{t.name}</span>
            <span className="flex-1 truncate text-xs text-muted">{t.path}</span>
            <button className="text-muted hover:text-bad" onClick={() => save({ export_targets: settings.export_targets.filter((_, j) => j !== i) })}>
              <Trash2 size={14} />
            </button>
          </div>
        ))}
        <div className="grid grid-cols-[1fr_120px_2fr_auto] items-end gap-2">
          <Field label="Name">
            <input className={inputCls} placeholder="My Unity game" value={target.name} onChange={(e) => setTarget({ ...target, name: e.target.value })} />
          </Field>
          <Field label="App">
            <select className={inputCls} value={target.kind} onChange={(e) => setTarget({ ...target, kind: e.target.value as typeof target.kind })}>
              <option value="unity">Unity</option>
              <option value="godot">Godot</option>
              <option value="blender">Blender</option>
              <option value="folder">Folder</option>
            </select>
          </Field>
          <Field label="Project folder">
            <input className={inputCls} placeholder={"D:\\Games\\MyGame"} value={target.path} onChange={(e) => setTarget({ ...target, path: e.target.value })} />
          </Field>
          <Button
            disabled={!target.name || !target.path}
            onClick={() => save({ export_targets: [...settings.export_targets, target] }).then(() => setTarget({ name: '', kind: 'unity', path: '' }))}
          >
            <Plus size={14} /> Add
          </Button>
        </div>
      </Card>

      <Card className="space-y-4 p-5">
        <div>
          <h2 className="font-semibold">Use AI Store from other AI apps (MCP)</h2>
          <p className="text-sm text-muted">
            Claude, Gemini CLI, Cursor, VS Code and other MCP clients can search, install and run your offline models (chat, images, transcription, voices,
            pipelines, export to Unity) through AI Store.
          </p>
        </div>
        <Snippet title="Claude Desktop / Cursor / VS Code: add to the MCP config file" code={mcpJson} />
        <Snippet title="Claude Code" code={`claude mcp add ai-store -- ${[mcpCmd, ...mcpArgs].map(quote).join(' ')}`} />
        <Snippet title="Gemini CLI: add to ~/.gemini/settings.json" code={mcpJson} />
      </Card>

      <Card className="space-y-2 p-5 text-sm">
        <h2 className="font-semibold">This PC</h2>
        {hw && (
          <div className="grid grid-cols-2 gap-y-1 text-xs text-muted">
            <span>CPU</span>
            <span className="text-text">
              {hw.cpu} ({hw.cpu_cores} threads)
            </span>
            <span>Graphics</span>
            <span className="text-text">
              {hw.gpu ?? 'none'} · {hw.vram_gb} GB · {hw.backend}
            </span>
            <span>Memory</span>
            <span className="text-text">{hw.ram_gb} GB</span>
            <span>Tier</span>
            <span className="text-text">{hw.tier_label}</span>
            <span>Detected by</span>
            <span className="text-text">{hw.detected_by === 'llmfit' ? 'llmfit (open source)' : 'built-in fallback'}</span>
          </div>
        )}
      </Card>
    </div>
  )
}
