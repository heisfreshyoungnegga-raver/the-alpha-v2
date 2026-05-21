const WS_URL = 'ws://127.0.0.1:8765'
const HTTP_URL = 'http://127.0.0.1:8732'

export class AlphaAPI {
  private ws: WebSocket | null = null
  private handlers = new Map<string, (data: unknown) => void>()
  private reconnectTimer: number | null = null

  connect() {
    if (this.ws?.readyState === WebSocket.OPEN) return
    this.ws = new WebSocket(WS_URL)

    this.ws.onmessage = (event) => {
      try {
        const msg = JSON.parse(event.data)
        const handler = this.handlers.get(msg.type)
        if (handler) handler(msg.data)
      } catch { }
    }

    this.ws.onclose = () => {
      this.reconnectTimer = window.setTimeout(() => this.connect(), 3000)
    }
  }

  disconnect() {
    if (this.reconnectTimer) clearTimeout(this.reconnectTimer)
    this.ws?.close()
    this.ws = null
  }

  on(type: string, handler: (data: unknown) => void) {
    this.handlers.set(type, handler)
  }

  send(type: string, data: Record<string, unknown> = {}) {
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({ type, ...data }))
    }
  }

  async httpGet(path: string): Promise<unknown> {
    const res = await fetch(`${HTTP_URL}${path}`)
    if (!res.ok) throw new Error(`HTTP ${res.status}`)
    return res.json()
  }

  async httpPost(path: string, data: unknown): Promise<unknown> {
    const res = await fetch(`${HTTP_URL}${path}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    })
    if (!res.ok) throw new Error(`HTTP ${res.status}`)
    return res.json()
  }
}

export const api = new AlphaAPI()
