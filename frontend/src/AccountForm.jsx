import { useState } from 'react'
import { api } from './api.js'

export default function AccountForm({ register, onLogin, onNavigate }) {
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  async function submit(event) {
    event.preventDefault()
    setBusy(true); setError('')
    const fields = Object.fromEntries(new FormData(event.currentTarget))
    try {
      const data = await api(`/api/auth/${register ? 'register' : 'login'}`, {
        method: 'POST', body: JSON.stringify(fields),
      })
      if (register) onNavigate('login', 'Account created. You can now log in.')
      else onLogin(data)
    } catch (e) { setError(e.message) }
    finally { setBusy(false) }
  }
  return <section className="mx-auto max-w-md rounded-2xl border border-stone-200 bg-white p-6 shadow-sm">
    <h1 className="text-3xl font-bold">{register ? 'Create your account' : 'Welcome back'}</h1>
    <p className="mt-3 text-stone-600">Save your favorite animals and revisit your scans.</p>
    <form onSubmit={submit} className="mt-6 space-y-5">
      <label className="block font-medium">Username<input name="username" required maxLength={50} autoComplete="username" className="mt-2 w-full rounded-lg border border-stone-400 p-3" /></label>
      {register && <label className="block font-medium">Email<input name="email" type="email" required maxLength={255} autoComplete="email" className="mt-2 w-full rounded-lg border border-stone-400 p-3" /></label>}
      <label className="block font-medium">Password<input name="password" type="password" required minLength={register ? 8 : 1} maxLength={128} autoComplete={register ? 'new-password' : 'current-password'} aria-describedby={register ? 'password-help' : undefined} className="mt-2 w-full rounded-lg border border-stone-400 p-3" /></label>
      {register && <p id="password-help" className="text-sm text-stone-600">Use at least 8 characters, including a letter and a number. Usernames are case-sensitive.</p>}
      {error && <p role="alert" className="rounded-lg bg-red-50 p-3 text-red-800">{error}</p>}
      <button disabled={busy} className="w-full rounded-lg bg-[#244b3b] p-3 font-semibold text-white disabled:opacity-50">{busy ? 'Please wait…' : register ? 'Register' : 'Log in'}</button>
    </form>
    <button onClick={() => onNavigate(register ? 'login' : 'register')} className="mt-5 underline">{register ? 'Already registered? Log in' : 'New here? Create an account'}</button>
  </section>
}
