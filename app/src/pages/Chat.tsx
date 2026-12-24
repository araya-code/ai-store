import { LoaderCircle, Power } from 'lucide-react'
import { useEffect, useState } from 'react'
import { useApp } from '../App'
import { api } from '../api'
import { Button, cx, inputCls } from '../ui'
import { NeedsSetup } from '../setup'

// Chat reuses llama.cpp's own built-in web UI (llama-server), shown inside AI Store.
export default function ChatPage({ preselect }: { preselect?: string }) {
  const { models } = useApp()
  const chatModels = models.filter((m) => m.app === 'chat' && m.installed)
  const [sel, setSel] = useState<string>(preselect && chatModels.some((m) => m.id === preselect) ? preselect : chatModels[0]?.id ?? '')
  const [url, setUrl] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)
  const [err, setErr] = useState<string | null>(null)

  useEffect(() => {
    if (!sel && chatModels[0]) setSel(chatModels[0].id)
  }, [chatModels, sel])

  const start = async (id: string) => {
    setBusy(true)
    setErr(null)
    setUrl(null)
    try {
      const r = await api.post<{ url: string }>('/api/chat/start', { model_id: id })
      setUrl(r.url)
    } catch (e) {
      setErr(String((e as Error).message))
    } finally {
      setBusy(false)
    }
  }

  if (chatModels.length === 0)
    return (
      <NeedsSetup app="chat" what="chat" />
    )

  return (
    <div className="flex h-full flex-col">
      <div className="flex items-center gap-3 border-b border-line px-6 py-3">
        <select className={cx(inputCls, 'max-w-xs')} value={sel} onChange={(e) => setSel(e.target.value)}>
          {chatModels.map((m) => (
            <option key={m.id} value={m.id}>
              {m.name}
            </option>
          ))}
        </select>
        <Button onClick={() => start(sel)} disabled={busy || !sel}>
          {busy ? <LoaderCircle size={15} className="animate-spin" /> : null} {url ? 'Restart' : 'Start chat'}
        </Button>
        {url && (
          <Button
            variant="ghost"
            onClick={async () => {
              await api.post('/api/chat/stop', { model_id: sel })
              setUrl(null)
            }}
          >
            <Power size={15} /> Unload
          </Button>
        )}
        <span className="ml-auto text-xs text-muted">Runs on llama.cpp · nothing leaves your PC</span>
      </div>
      {err && <pre className="m-6 whitespace-pre-wrap rounded-lg bg-bad/10 p-3 text-xs text-bad">{err}</pre>}
      {busy && <div className="p-10 text-center text-sm text-muted">Loading the model into memory…</div>}
      {url ? (
        <iframe title="chat" src={url} className="flex-1 border-0 bg-white" />
      ) : (
        !busy && <div className="p-10 text-center text-sm text-muted">Pick a model and press Start chat. You can attach images to vision models.</div>
      )}
    </div>
  )
}
