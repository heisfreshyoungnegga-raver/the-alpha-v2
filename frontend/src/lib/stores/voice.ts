export type VoiceState = 'idle' | 'listening' | 'processing' | 'speaking' | 'error'

let state = $state<VoiceState>('idle')
let confidence = $state(0)
let transcript = $state('')

export function getVoiceState() {
  return {
    get state() { return state },
    get confidence() { return confidence },
    get transcript() { return transcript },
    setState(s: VoiceState) { state = s },
    setConfidence(c: number) { confidence = c },
    setTranscript(t: string) { transcript = t },
  }
}
