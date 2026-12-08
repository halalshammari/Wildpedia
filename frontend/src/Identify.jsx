import { useEffect, useRef, useState } from 'react'
import { Camera, ImageUp, ShieldAlert } from 'lucide-react'
import { api } from './api.js'

const MAX_BYTES = 10 * 1024 * 1024
const TYPES = ['image/jpeg', 'image/png']
const title = value => value ? value.charAt(0).toUpperCase() + value.slice(1) : ''
const riskStyle = r => ({ High: 'bg-red-100 text-red-800', Moderate: 'bg-amber-100 text-amber-900', Low: 'bg-emerald-100 text-emerald-800' }[r] || 'bg-stone-100 text-stone-700')
const pick = 'flex cursor-pointer items-center gap-2 rounded-lg border border-[#244b3b] px-4 py-2 font-semibold text-[#244b3b] focus-within:ring-2 focus-within:ring-emerald-700'

export default function Identify({ user, onSpecies, onScan, onLogin }) {
  const [file, setFile] = useState(null)
  const [preview, setPreview] = useState(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [result, setResult] = useState(null)

  const request = useRef(null)
  useEffect(() => () => { if (preview) URL.revokeObjectURL(preview) }, [preview])
  useEffect(() => () => request.current?.abort(), [])

  function choose(event) {
    const chosen = event.target.files[0]
    event.target.value = ''
    if (!chosen || busy) return
    setResult(null); setError(''); setPreview(null)
    if (!TYPES.includes(chosen.type)) { setFile(null); setError('Please choose a JPEG or PNG image.'); return }
    if (chosen.size > MAX_BYTES) { setFile(null); setError('That image is larger than 10 MB. Please choose a smaller one.'); return }
    setFile(chosen)
    setPreview(URL.createObjectURL(chosen))
  }

  async function submit() {
    if (!file) return
    setBusy(true); setError(''); setResult(null)
    const body = new FormData()
    body.append('file', file)
    request.current = new AbortController()
    try { setResult(await api('/api/identify', { method: 'POST', body, signal: request.current.signal })) }
    catch (e) { if (e.name !== 'AbortError') setError(e.message) }
    finally { setBusy(false) }
  }

  const species = result?.species
  return <section className="mx-auto max-w-3xl">
    <h1 className="text-3xl font-bold">Identify an animal</h1>
    <p className="mt-3 text-stone-600">Use one clear photo of a single animal. {user ? 'Your scan is saved to your scan history.' : 'Guests can identify animals, but scans are not saved.'}</p>
    <div className="mt-6 rounded-2xl border border-stone-200 bg-white p-6">
      <div className="flex flex-wrap gap-3">
        <label className={pick}><ImageUp size={18} /> Choose a photo<input type="file" disabled={busy} accept="image/jpeg,image/png" onChange={choose} className="sr-only" /></label>
        <label className={pick}><Camera size={18} /> Take a photo<input type="file" disabled={busy} accept="image/jpeg,image/png" capture="environment" onChange={choose} className="sr-only" /></label>
      </div>
      {preview && <img src={preview} alt="Your selected photo" className="mt-5 max-h-80 w-full rounded-lg bg-stone-100 object-contain" />}
      <button onClick={submit} disabled={!file || busy} className="mt-5 rounded-lg bg-[#244b3b] px-5 py-3 font-semibold text-white disabled:opacity-50">{busy ? 'Identifying…' : 'Identify'}</button>
      {error && <p role="alert" className="mt-4 rounded-lg bg-red-50 p-3 text-red-800">{error}</p>}
    </div>
    {result && <article className="mt-6 space-y-4 rounded-2xl border border-stone-200 bg-white p-6" aria-live="polite">
      {species ? <>
        <h2 className="text-2xl font-bold">{title(species.common_name)}</h2>
        <p className="italic text-stone-500">{species.scientific_name}</p>
        <p>Confidence: {Number(result.confidence).toFixed(1)}%</p>
        <span className={`inline-block rounded-full px-3 py-1 text-sm font-medium ${riskStyle(species.risk_level)}`}>{species.risk_level} risk</span>
        {species.is_hazardous && <div className="rounded-xl border border-amber-200 bg-amber-50 p-4 text-amber-950"><h3 className="mb-2 flex items-center gap-2 font-bold"><ShieldAlert size={20} /> Safety warning</h3><p>{species.first_aid_guidance || 'Safety guidance unavailable.'}</p><p className="mt-3 text-sm">General information only. Do not rely on an AI identification for safety or medical decisions.</p></div>}
        <button onClick={() => onSpecies(species.species_id)} className="block font-semibold underline">Open animal profile</button>
      </> : <>
        <h2 className="text-2xl font-bold">{result.recognized ? 'Prediction available' : 'Not recognized'}</h2>
        <p>{result.message}</p>
        {result.confidence != null && <p>Confidence: {Number(result.confidence).toFixed(1)}%</p>}
      </>}
      {result.save_warning && <p role="status" className="rounded-lg bg-amber-50 p-3 text-amber-950">{result.save_warning}</p>}
      {result.scan_id && <button onClick={() => onScan(result.scan_id)} className="block font-semibold underline">View in scan history</button>}
      {!user && <p className="text-sm text-stone-600">Want to keep your scans? <button onClick={onLogin} className="underline">Log in</button> to save them.</p>}
    </article>}
  </section>
}
