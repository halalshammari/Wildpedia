import { useEffect, useState } from 'react'
import Encyclopedia from './Encyclopedia.jsx'
import Home from './Home.jsx'
import Identify from './Identify.jsx'
import AccountForm from './AccountForm.jsx'
import PersonalPages from './PersonalPages.jsx'
import { api, setAccessToken } from './api.js'

export default function App() {
  const [user, setUser] = useState(null)
  const [page, setPage] = useState('home')
  const [speciesId, setSpeciesId] = useState(null)
  const [scanId, setScanId] = useState(null)
  const [notice, setNotice] = useState('')
  const [loggingOut, setLoggingOut] = useState(false)
  useEffect(() => {
    function expired() { setUser(null); setPage('login'); setNotice('Your session ended. Please log in again.') }
    window.addEventListener('wildpedia-session-expired', expired)
    return () => window.removeEventListener('wildpedia-session-expired', expired)
  }, [])
  function navigate(next, message = '') {
    setNotice(message); setSpeciesId(null); setScanId(null)
    if (!user && ['favorites', 'history'].includes(next)) {
      setPage('login'); setNotice('Please log in to access your personal features.')
    } else setPage(next)
  }
  function login(data) { setAccessToken(data.access_token); setUser(data.user); navigate('encyclopedia', 'You are now logged in.') }
  function openSpecies(id) { setSpeciesId(id); setPage('encyclopedia'); setNotice('') }
  function openScan(id) { setScanId(id); setPage('history') }
  async function logout() {
    setLoggingOut(true)
    try { await api('/api/auth/logout', { method: 'POST' }); setAccessToken(null); setUser(null); navigate('encyclopedia', 'You are now logged out.') }
    catch (e) { setNotice(e.message) }
    finally { setLoggingOut(false) }
  }
  return <div className="min-h-screen bg-[#f7f6ef] text-[#243c31]">
    <nav aria-label="Main navigation" className="border-b border-stone-200 bg-white px-5 py-4">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-4">
        <button onClick={() => navigate('home')} className="mr-auto text-xl font-bold">Wildpedia</button>
        {['home', 'identify', 'encyclopedia', 'favorites', 'history'].map(item => <button key={item} onClick={() => navigate(item)} aria-current={page === item ? 'page' : undefined} className={`rounded-lg px-3 py-2 ${page === item ? 'bg-emerald-100 font-bold' : 'hover:bg-stone-100'}`}>{item === 'history' ? 'Scan history' : item.charAt(0).toUpperCase() + item.slice(1)}</button>)}
        {user ? <><span className="max-w-40 truncate text-sm">{user.username}</span><button onClick={logout} disabled={loggingOut} className="underline">{loggingOut ? 'Logging out…' : 'Log out'}</button></> : <><button onClick={() => navigate('login')} className="underline">Log in</button><button onClick={() => navigate('register')} className="rounded-lg bg-[#244b3b] px-3 py-2 text-white">Register</button></>}
      </div>
    </nav>
    {notice && <p role="status" className="mx-auto mt-4 max-w-6xl rounded-lg bg-emerald-50 p-4">{notice}</p>}
    {page === 'encyclopedia' ? <Encyclopedia key={`${speciesId || 'list'}-${user?.user_id || 'guest'}`} initialSpeciesId={speciesId} user={user} onLogin={() => navigate('login', 'Log in to save this animal.')} /> : <main className="mx-auto max-w-6xl px-5 py-10">
      {page === 'home' ? <Home onNavigate={navigate} /> : page === 'identify' ? <Identify user={user} onSpecies={openSpecies} onScan={openScan} onLogin={() => navigate('login', 'Log in to save your scans.')} /> : ['login', 'register'].includes(page) ? <AccountForm key={page} register={page === 'register'} onLogin={login} onNavigate={navigate} /> : user && <PersonalPages key={`${page}-${scanId || 'list'}-${user.user_id}`} kind={page} scanId={scanId} onSpecies={openSpecies} onScan={openScan} />}
    </main>}
  </div>
}
