import { api } from './api.js'
import FavoriteButton from './FavoriteButton.jsx'
import { useEffect, useState } from 'react'
import { Search, Leaf, PawPrint, ArrowLeft, ArrowUpRight, ShieldAlert, SlidersHorizontal } from 'lucide-react'

const initial = { name: '', habitat: '', conservation_status: '', risk_level: '' }
const fields = [['scientific_name','Scientific classification'], ['taxonomy_class','Class'], ['taxonomy_order','Order'], ['taxonomy_family','Family'], ['habitat','Habitat'], ['diet','Diet'], ['conservation_status','Conservation status']]
const title = s => s ? s.charAt(0).toUpperCase() + s.slice(1) : ''
const riskStyle = r => ({High:'bg-red-100 text-red-800',Moderate:'bg-amber-100 text-amber-900',Low:'bg-emerald-100 text-emerald-800'}[r] || 'bg-stone-100 text-stone-700')
function AnimalPhoto({ name, profile = false }) {
  const [failed, setFailed] = useState(false)
  return <div className={`relative overflow-hidden rounded-xl bg-[#e9efe2] ${profile ? 'h-64 md:h-96' : 'h-48'} w-full`}>
    {failed ? <div className="flex h-full items-center justify-center text-[#386348]"><PawPrint size={42}/></div> : <img src={`/animals/${encodeURIComponent(name.toLowerCase().trim())}.jpg`} alt={title(name)} loading={profile ? 'eager' : 'lazy'} onError={()=>setFailed(true)} className="h-full w-full object-cover"/>}
  </div>
}
async function read(url, signal) {
  return api(url, { signal })
}
export default function Encyclopedia({ initialSpeciesId = null, user = null, onLogin }) {
  const [filters, setFilters] = useState(initial)
  const [catalog, setCatalog] = useState([])
  const [animals, setAnimals] = useState([])
  const [selected, setSelected] = useState(initialSpeciesId)
  const [detail, setDetail] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [retry, setRetry] = useState(0)
  useEffect(() => {
    const c = new AbortController()
    read('/api/species', c.signal).then(setCatalog).catch(e => { if(e.name !== 'AbortError') setError(e.message) })
    return () => c.abort()
  }, [retry])
  useEffect(() => {
    const c = new AbortController()
    const timer = setTimeout(async () => {
      setLoading(true); setError('')
      const params = new URLSearchParams(Object.entries(filters).filter(([,v]) => v.trim()))
      try { setAnimals(await read(`/api/species?${params}`, c.signal)) }
      catch(e) { if(e.name !== 'AbortError') setError(e.message) }
      finally { if(!c.signal.aborted) setLoading(false) }
    }, 200)
    return () => { clearTimeout(timer); c.abort() }
  }, [filters, retry])
  useEffect(() => {
    if (!selected) return
    const c = new AbortController()
    read(`/api/species/${selected}`, c.signal).then(setDetail).catch(e => {if(e.name !== 'AbortError') setError(e.message)})
    return () => c.abort()
  }, [selected, retry])
  const options = key => [...new Set(catalog.map(a => a[key]).filter(Boolean))].sort()
  function change(key,value) {setFilters(f => ({...f,[key]:value}))}
  function open(id) {setDetail(null); setError(''); setSelected(id); window.scrollTo(0,0)}
  function back() {setSelected(null); setDetail(null); setError('')}
  return <div className="min-h-screen bg-[#f7f6ef] text-[#243c31]">
    <header className="border-b border-[#d9dfd2] bg-[#faf9f4]"><div className="mx-auto flex max-w-6xl items-center justify-between px-5 py-5"><button onClick={back} className="flex items-center gap-2 text-xl font-bold"><Leaf size={25}/> Wildpedia</button><span className="text-sm font-medium text-[#526b58]">Animal Encyclopedia</span></div></header>
    <main className="mx-auto max-w-6xl px-5 py-8 md:py-12">
      {error && <div role="alert" className="mb-5 rounded-xl border border-red-200 bg-red-50 p-4 text-red-800">Unable to load animal data. Check that FastAPI is running. <button className="underline" onClick={()=>setRetry(n=>n+1)}>Retry</button></div>}
      {selected ? <><button onClick={back} className="mb-6 flex items-center gap-2 font-semibold"><ArrowLeft size={18}/> Back to encyclopedia</button>
        {!detail ? <p role="status">{error ? 'Profile unavailable.' : 'Loading animal profile…'}</p> : <article className="overflow-hidden rounded-3xl border border-[#d9dfd2] bg-white">
          <div className="bg-[#244b3b] p-7 text-white md:p-10"><div className="mb-4 text-xs font-semibold uppercase tracking-widest text-emerald-200">Wildlife profile</div><h1 className="text-4xl font-bold md:text-5xl">{title(detail.common_name)}</h1><p className="mt-2 italic text-emerald-100">{detail.scientific_name}</p><span className={`mt-5 inline-block rounded-full px-3 py-1 text-sm font-medium ${riskStyle(detail.risk_level)}`}>{detail.risk_level} risk</span></div>
          <div className="space-y-7 p-6 md:p-9"><FavoriteButton key={detail.species_id} speciesId={detail.species_id} user={user} onLogin={onLogin} /><AnimalPhoto key={detail.common_name} name={detail.common_name} profile/><dl className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">{fields.map(([key,label])=><div key={key} className="rounded-xl bg-stone-50 p-4"><dt className="text-xs font-bold uppercase tracking-wide text-stone-500">{label}</dt><dd className="mt-2">{detail[key] || 'Not available'}</dd></div>)}</dl><section><h2 className="mb-2 text-xl font-bold">Behavior</h2><p className="leading-relaxed">{detail.behavior}</p></section>{detail.is_hazardous && <section className="rounded-xl border border-amber-200 bg-amber-50 p-5 text-amber-950"><h2 className="mb-2 flex items-center gap-2 font-bold"><ShieldAlert size={20}/> Safety warning</h2><p>{detail.first_aid_guidance || 'Safety guidance unavailable.'}</p><p className="mt-3 text-sm">General information only. Do not rely on an AI identification for safety or medical decisions.</p></section>}</div>
        </article>}</> : <>
        <section className="rounded-3xl bg-[#244b3b] p-8 text-white md:p-12"><p className="mb-4 flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.2em] text-emerald-200"><Leaf size={16}/> Explore the natural world</p><h1 className="max-w-2xl text-4xl font-bold tracking-tight md:text-6xl">Discover wildlife.</h1><p className="mt-4 max-w-xl leading-relaxed text-emerald-100">Explore animal profiles, learn about their habitats and behavior, and understand potential safety risks.</p><p className="mt-7 text-sm font-medium">{catalog.length} animal categories in our collection</p></section>
        <section className="mt-7 rounded-2xl border border-[#d9dfd2] bg-white p-5"><div className="flex items-center gap-2 font-semibold"><SlidersHorizontal size={18}/> Explore the collection</div><div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-4"><label className="block text-sm font-medium">Search animals<div className="mt-1 flex items-center gap-2 rounded-lg border border-stone-300 px-3 py-2"><Search size={17}/><input className="w-full min-w-0 outline-none" placeholder="e.g. bear" value={filters.name} onChange={e=>change('name',e.target.value)}/></div></label>{[['habitat','Habitat'],['conservation_status','Conservation status'],['risk_level','Risk level']].map(([key,label])=><label key={key} className="block text-sm font-medium">{label}<select className="mt-1 w-full rounded-lg border border-stone-300 bg-white px-3 py-2" value={filters[key]} onChange={e=>change(key,e.target.value)}><option value="">All</option>{options(key).map(v=><option key={v}>{v}</option>)}</select></label>)}</div><button onClick={()=>setFilters(initial)} className="mt-4 text-sm font-semibold underline">Clear filters</button></section>
        <div className="my-6 flex items-center justify-between"><h2 className="text-xl font-bold">Animal directory</h2><p role="status" className="text-sm text-stone-600">{loading ? 'Loading…' : `${animals.length} results`}</p></div>
        {!loading && !error && animals.length===0 && <p className="rounded-xl bg-white p-8 text-center">No matching animals. Try different filters.</p>}
        {!loading && !error && <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">{animals.map(a=><button key={a.species_id} onClick={()=>open(a.species_id)} className="group flex flex-col rounded-2xl border border-[#d9dfd2] bg-white p-5 text-left transition hover:-translate-y-1 hover:shadow-md focus-visible:ring-2 focus-visible:ring-emerald-700"><AnimalPhoto name={a.common_name}/><div className="mb-3 mt-4 flex w-full items-center justify-end"><span className={`rounded-full px-3 py-1 text-xs font-semibold ${riskStyle(a.risk_level)}`}>{a.risk_level} risk</span></div><h3 className="text-xl font-bold">{title(a.common_name)}</h3><p className="mt-1 text-sm italic text-stone-500">{a.scientific_name}</p><p className="my-4 text-sm leading-relaxed text-stone-600">{a.habitat}</p><div className="mt-auto flex w-full items-center justify-between border-t border-stone-100 pt-3 text-sm font-semibold">View profile <ArrowUpRight size={17}/></div></button>)}</div>}
      </>}
    </main><footer className="border-t border-[#d9dfd2] px-5 py-6 text-center text-sm text-stone-600">Wildpedia · Educational wildlife information · Development dataset</footer>
  </div>
}
