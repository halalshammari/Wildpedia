import { useEffect, useState } from 'react'
import { api } from './api.js'

const title = value => value ? value.charAt(0).toUpperCase() + value.slice(1) : 'Unrecognized / low confidence'
const date = value => new Date(value).toLocaleString()

function PrivateImage({ url, large = false }) {
  const [src, setSrc] = useState(null)
  useEffect(() => {
    const controller = new AbortController()
    let objectUrl
    api(url, { blob: true, signal: controller.signal }).then(blob => {
      if (!controller.signal.aborted) { objectUrl = URL.createObjectURL(blob); setSrc(objectUrl) }
    }).catch(() => {})
    return () => { controller.abort(); if (objectUrl) URL.revokeObjectURL(objectUrl) }
  }, [url])
  return src ? <img src={src} alt="Your submitted scan" className={`${large ? 'max-h-96' : 'h-40'} w-full rounded-lg bg-stone-100 object-contain`} /> : <div className="rounded-lg bg-stone-100 p-6 text-stone-600">Image unavailable or loading</div>
}

export default function PersonalPages({ kind, scanId, onSpecies, onScan }) {
  const [items, setItems] = useState(null)
  const [error, setError] = useState('')
  const [reload, setReload] = useState(0)
  const [offset, setOffset] = useState(0)
  const [busy, setBusy] = useState(false)
  const history = kind === 'history'
  const path = scanId ? `/api/history/${scanId}` : history ? `/api/history?limit=50&offset=${offset}` : '/api/favorites'
  useEffect(() => {
    const controller = new AbortController()
    api(path, { signal: controller.signal }).then(setItems)
      .catch(e => { if (e.name !== 'AbortError') setError(e.message) })
    return () => controller.abort()
  }, [path, reload])
  function refresh() { setError(''); setItems(null); setReload(n => n + 1) }
  function paginate(delta) { setError(''); setItems(null); setOffset(n => Math.max(0, n + delta)) }
  async function remove(id) {
    setBusy(true); setError('')
    try { await api(`/api/favorites/${id}`, { method: 'DELETE' }); setItems(list => list.filter(item => item.species_id !== id)) }
    catch (e) { setError(e.message) }
    finally { setBusy(false) }
  }
  return <section>
    <h1 className="text-3xl font-bold">{scanId ? 'Scan details' : history ? 'Your scan history' : 'Your favorites'}</h1>
    {error && <div role="alert" className="my-5 rounded-lg bg-red-50 p-4 text-red-800">{error} <button onClick={refresh} className="underline">Try again</button></div>}
    {!items && !error && <p role="status" className="mt-5">Loading…</p>}
    {items && scanId && <article className="mt-6 space-y-5 rounded-xl bg-white p-6">
      <PrivateImage key={items.image_url} url={items.image_url} large />
      <h2 className="text-2xl font-bold">{title(items.common_name)}</h2>
      <p>{date(items.scanned_at)}</p><p>Status: {items.status === 'recognized' ? 'Recognized' : 'Unrecognized / low confidence'}</p>
      <p>Confidence: {items.confidence == null ? 'Not available' : `${(Number(items.confidence) * 100).toFixed(1)}%`}</p>
      {items.species_id && <button onClick={() => onSpecies(items.species_id)} className="font-semibold underline">Open animal profile</button>}
    </article>}
    {Array.isArray(items) && <>
      {items.length === 0 && <p className="mt-6 rounded-xl bg-white p-8">{history ? offset ? 'No more scans.' : 'No scans yet. Your saved animal identifications will appear here.' : 'No favorites yet. Open an animal profile and select “Save to favorites”.'}</p>}
      <div className="mt-6 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">{items.map(item => <article key={item.scan_id || item.species_id} className="rounded-xl border border-stone-200 bg-white p-5">
        {history ? <PrivateImage url={item.image_url} /> : <img src={`/animals/${encodeURIComponent(item.common_name)}.jpg`} alt={title(item.common_name)} className="h-40 w-full rounded-lg object-cover" />}
        <h2 className="mt-4 text-xl font-bold">{title(item.common_name)}</h2>
        <p className="my-3 text-stone-600">{history ? date(item.scanned_at) : `${item.risk_level} risk`}</p>
        <button onClick={() => history ? onScan(item.scan_id) : onSpecies(item.species_id)} className="font-semibold underline">{history ? 'View scan' : 'Open animal profile'}</button>
        {!history && <button onClick={() => remove(item.species_id)} disabled={busy} className="ml-4 text-red-700 underline disabled:opacity-50">Remove</button>}
      </article>)}</div>
      {history && <div className="mt-6 flex gap-5"><button disabled={offset === 0} onClick={() => paginate(-50)} className="underline disabled:opacity-40">Newer scans</button><button disabled={items.length < 50} onClick={() => paginate(50)} className="underline disabled:opacity-40">Older scans</button></div>}
    </>}
  </section>
}
