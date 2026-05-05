import { useEffect } from 'react'

const services = [
  { icon: '🔄', title: 'P2P Energy Trading', desc: 'List and buy surplus solar energy directly with neighbours and local businesses on our decentralised marketplace.', color: '#00d4ff', boxClass: 'icon-box-blue' },
  { icon: '🧠', title: 'AI Energy Forecasting', desc: 'Get 24-hour ahead predictions for your solar generation and home consumption, powered by our bidirectional LSTM deep learning model.', color: '#00ff88', boxClass: 'icon-box-green' },
  { icon: '⛓️', title: 'Blockchain Settlement', desc: 'Every trade is automatically settled via Polygon smart contracts — instant, transparent, and tamper-proof.', color: '#7b2fbe', boxClass: 'icon-box-purple' },
  { icon: '📊', title: 'Real-Time Dashboard', desc: 'Monitor your generation, consumption, trades, and earnings from a single interactive dashboard with live data.', color: '#00d4ff', boxClass: 'icon-box-blue' },
  { icon: '🔬', title: 'Simulation & Analytics', desc: 'Simulate different energy scenarios and analyse historical trading patterns to optimise your strategy.', color: '#00ff88', boxClass: 'icon-box-green' },
]

export default function ServicesSection() {
  useEffect(() => {
    const els = document.querySelectorAll('.svc-fade')
    const obs = new IntersectionObserver(entries => {
      entries.forEach(e => { if (e.isIntersecting) e.target.classList.add('visible') })
    }, { threshold: 0.1 })
    els.forEach(el => obs.observe(el))
    return () => obs.disconnect()
  }, [])

  return (
    <section id="services" className="landing-section" style={{ background: 'linear-gradient(180deg, #0a1020 0%, #080c18 100%)', position: 'relative' }}>
      <div className="orb" style={{ width: 500, height: 500, top: '20%', left: '-150px', background: 'radial-gradient(circle, rgba(0,212,255,0.06) 0%, transparent 70%)' }} />
      <div className="orb" style={{ width: 400, height: 400, bottom: '10%', right: '-100px', background: 'radial-gradient(circle, rgba(123,47,190,0.08) 0%, transparent 70%)', animationDelay: '-3s' }} />

      <div className="landing-container">
        <div className="svc-fade fade-up" style={{ textAlign: 'center', marginBottom: '4rem' }}>
          <p className="section-tag">What We Offer</p>
          <div className="section-divider" style={{ margin: '0 auto 1.5rem' }} />
          <h2 className="section-title">
            Everything You Need to{' '}
            <span className="gradient-text">Trade Energy</span>
          </h2>
          <p className="section-sub" style={{ margin: '0 auto', textAlign: 'center' }}>
            A complete ecosystem of tools and services designed to make peer-to-peer energy trading effortless and profitable.
          </p>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1.5rem' }}>
          {services.map((s, i) => (
            <div key={s.title} className="svc-fade fade-up l-card" style={{ padding: '2rem', transitionDelay: `${i * 0.08}s`, position: 'relative', overflow: 'hidden' }}>
              {/* Hover glow */}
              <div style={{ position: 'absolute', top: 0, right: 0, width: 120, height: 120, background: `radial-gradient(circle, ${s.color}10 0%, transparent 70%)`, borderRadius: '50%', transform: 'translate(30%, -30%)', transition: 'opacity 0.3s', opacity: 0.5 }} />
              <div className={`icon-box ${s.boxClass}`}>{s.icon}</div>
              <h3 style={{ fontFamily: "'Space Grotesk', sans-serif", fontSize: '1.1rem', fontWeight: 700, color: '#e8f0fe', marginBottom: '0.75rem' }}>{s.title}</h3>
              <p style={{ color: '#8899bb', fontSize: '0.9rem', lineHeight: 1.7, margin: 0, position: 'relative', zIndex: 1 }}>{s.desc}</p>
            </div>
          ))}
        </div>
      </div>

      <style>{`
        @media(max-width:900px){#services div[style*="repeat(3"]{grid-template-columns:repeat(2,1fr) !important}}
        @media(max-width:600px){#services div[style*="repeat(3"]{grid-template-columns:1fr !important}}
      `}</style>
    </section>
  )
}
