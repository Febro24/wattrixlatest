import { useEffect } from 'react'

const steps = [
  { num: '01', title: 'Register Your Home', desc: 'Sign up and connect your smart meter. We onboard your solar panel data and configure your blockchain wallet automatically.', icon: '🏠' },
  { num: '02', title: 'AI Forecasts Your Energy', desc: 'Our LSTM model analyses your historical generation and consumption patterns and predicts the next 24 hours.', icon: '🤖' },
  { num: '03', title: 'List or Buy Energy', desc: 'When you have surplus, list it on the marketplace. When you need energy, browse available listings from nearby prosumers.', icon: '⚡' },
  { num: '04', title: 'Smart Contract Settles', desc: 'Once matched, a Polygon smart contract executes the transfer and payment automatically — no manual action required.', icon: '✅' },
]

export default function HowItWorksSection() {
  useEffect(() => {
    const els = document.querySelectorAll('.hiw-fade')
    const obs = new IntersectionObserver(entries => {
      entries.forEach(e => { if (e.isIntersecting) e.target.classList.add('visible') })
    }, { threshold: 0.15 })
    els.forEach(el => obs.observe(el))
    return () => obs.disconnect()
  }, [])

  return (
    <section id="how-it-works" className="landing-section grid-bg" style={{ background: 'linear-gradient(180deg, #080c18 0%, #0d1428 50%, #080c18 100%)', position: 'relative' }}>
      <div className="orb" style={{ width: 500, height: 500, top: '10%', right: '-200px', background: 'radial-gradient(circle, rgba(0,212,255,0.08) 0%, transparent 70%)' }} />

      <div className="landing-container">
        <div className="hiw-fade fade-up" style={{ textAlign: 'center', marginBottom: '4rem' }}>
          <p className="section-tag">How It Works</p>
          <div className="section-divider" style={{ margin: '0 auto 1.5rem' }} />
          <h2 className="section-title">
            Trading Energy in{' '}
            <span className="gradient-text">4 Simple Steps</span>
          </h2>
          <p className="section-sub" style={{ margin: '0 auto', textAlign: 'center' }}>
            From registration to automated settlement — the entire process is designed to be effortless.
          </p>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
          {steps.map((step, i) => (
            <div key={step.num} className="hiw-fade fade-up" style={{ transitionDelay: `${i * 0.12}s`, display: 'flex', gap: '2rem', alignItems: 'flex-start' }}>
              {/* Timeline */}
              <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', flexShrink: 0 }}>
                <div className="step-number">{step.num}</div>
                {i < steps.length - 1 && (
                  <div style={{ width: 2, height: 60, background: 'linear-gradient(180deg, rgba(0,212,255,0.4), rgba(0,212,255,0.05))', marginTop: '0.5rem' }} />
                )}
              </div>

              {/* Card */}
              <div className="l-card" style={{ padding: '2rem', flex: 1, display: 'flex', gap: '1.5rem', alignItems: 'center' }}>
                <div style={{ fontSize: '2.5rem', flexShrink: 0 }}>{step.icon}</div>
                <div>
                  <h3 style={{ fontFamily: "'Space Grotesk', sans-serif", fontSize: '1.2rem', fontWeight: 700, color: '#e8f0fe', marginBottom: '0.5rem' }}>{step.title}</h3>
                  <p style={{ color: '#8899bb', fontSize: '0.95rem', lineHeight: 1.7, margin: 0 }}>{step.desc}</p>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      <style>{`
        @media(max-width:600px){
          #how-it-works .l-card{flex-direction:column !important; text-align:center}
        }
      `}</style>
    </section>
  )
}
