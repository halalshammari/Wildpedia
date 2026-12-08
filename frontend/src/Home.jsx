import { Leaf, Camera, BookOpen } from 'lucide-react'

export default function Home({ onNavigate }) {
  return <section className="rounded-3xl bg-[#244b3b] p-8 text-white md:p-12">
    <p className="mb-4 flex items-center gap-2 text-sm font-semibold text-emerald-200"><Leaf size={16} /> Wildpedia</p>
    <h1 className="max-w-2xl text-4xl font-bold tracking-tight md:text-6xl">Photograph an animal. Learn what it is.</h1>
    <p className="mt-4 max-w-xl leading-relaxed text-emerald-100">Upload or take a photo to identify an animal, then read its habitat, diet, behavior and safety guidance. No account is needed; sign in to keep favorites and a private scan history.</p>
    <div className="mt-8 flex flex-wrap gap-3">
      <button onClick={() => onNavigate('identify')} className="flex items-center gap-2 rounded-lg bg-white px-5 py-3 font-semibold text-[#244b3b] focus-visible:ring-2 focus-visible:ring-emerald-200"><Camera size={18} /> Identify an animal</button>
      <button onClick={() => onNavigate('encyclopedia')} className="flex items-center gap-2 rounded-lg border border-emerald-200 px-5 py-3 font-semibold focus-visible:ring-2 focus-visible:ring-emerald-200"><BookOpen size={18} /> Browse the encyclopedia</button>
    </div>
    <p className="mt-8 max-w-xl text-sm text-emerald-100">The model is trained on 50 animal categories. Low-confidence results are flagged, but even confident predictions can be wrong.</p>
  </section>
}
