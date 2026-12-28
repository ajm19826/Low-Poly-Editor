import { useEffect, useState } from 'react'
import { Mic2 } from 'lucide-react'

interface Voice { id: string; name: string; language: string; characteristics: string }

export default function VoiceLibrary() {
  const [voices, setVoices] = useState<Voice[]>([])
  const [status, setStatus] = useState('Loading local voices...')
  useEffect(() => {
    fetch('/api/voices').then(r => r.json()).then(data => { setVoices(data.voices); setStatus('Local Windows voices') }).catch(() => setStatus('Voice catalog unavailable'))
  }, [])
  return <div className="content"><section className="library-page"><div className="section-title"><h3>Voice Library</h3><span>{status}</span></div><div className="voice-grid">{voices.map(voice => <article key={voice.id}><div className="voice-icon"><Mic2/></div><h4>{voice.name}</h4><p>{voice.characteristics}</p><small>{voice.language}</small><button onClick={async () => { const r = await fetch('/api/projects'); const projects = await r.json(); if (!projects.length) return; await fetch(`/api/projects/${projects[0].id}/dialogue`, {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({text:`Hello, this is ${voice.name}.`, character_id:'preview', voice:{speaker_id:voice.id}})}); setStatus(`${voice.name} preview generated`) }}>Preview</button></article>)}</div></section></div>
}
