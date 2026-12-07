import { useEffect, useState } from 'react'
import { api } from './api.js'

export default function FavoriteButton({ speciesId, user, onLogin }) {
  const [saved, setSaved] = useState(false)
  const [loading, setLoading] = useState(Boolean(user))
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  useEffect(() => {
    if (!user) return
    const controller = new AbortController()
    api('/api/favorites', { signal: controller.signal })
      .then(items => setSaved(items.some(item => item.species_id === speciesId)))
      .catch(e => { if (e.name !== 'AbortError') setError(e.message) })
      .finally(() => { if (!controller.signal.aborted) setLoading(false) })
    return () => controller.abort()
  }, [user, speciesId])
  async function toggle() {
    if (!user) { onLogin(); return }
    setBusy(true); setError('')
    try {
      await api(saved ? `/api/favorites/${speciesId}` : '/api/favorites', {
        method: saved ? 'DELETE' : 'POST',
        ...(saved ? {} : { body: JSON.stringify({ species_id: speciesId }) }),
      })
      setSaved(!saved)
    } catch (e) { setError(e.message) }
    finally { setBusy(false) }
  }
  return <div className="my-4">
    <button onClick={toggle} disabled={loading || busy} aria-pressed={saved} className="rounded-lg border border-[#244b3b] px-4 py-2 font-semibold text-[#244b3b] disabled:opacity-50">{loading ? 'Loading favorite…' : busy ? 'Saving…' : saved ? 'Remove from favorites' : 'Save to favorites'}</button>
    {error && <p role="alert" className="mt-2 text-red-700">{error}</p>}
  </div>
}
