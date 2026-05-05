import { useEffect } from 'react'

const plans = [
  {
    name: 'Starter',
    price: 'Free',
    period: 'forever',
    desc: 'Perfect for getting started with energy trading.',
    features: ['Up to 1 smart meter', 'Basic AI forecasts', 'Community marketplace', '5 trades/month', 'Email support'],
    cta: 'Start Free',
    popular: false,
  },
  {
    name: 'Prosumer',
    price: '₹499',
    period: '/month',
    desc: 'For active solar owners who want maximum returns.',
    features: ['Unlimited smart meters', 'Advanced AI forecasting', 'Real-time dashboard', 'Unlimited trades', 'Priority support', 'Trading analytics'],
    cta: 'Go Prosumer',
    popular: true,
  },
  {
    name: 'Business',
    price: 'Custom',
    period: 'pricing',
    desc: 'For housing societies and commercial enterprises.',
    features: ['Multi-meter support', 'Custom smart contracts', 'Dedicated analytics', 'API access', 'SLA guarantee', 'Account manager'],
    cta: 'Contact Sales',
    popular: false,
  },
]

export default function PricingSection() {
  useEffect(() => {
    const els = document.querySelectorAll('.price-fade')
    const obs = new IntersectionObserver(entries => {
      entries.forEach(e => { if (e.isIntersecting) e.target.classList.add('visible') })
    }, { threshold: 0.1 })
    els.forEach(el => obs.observe(el))
    return () => obs.disconnect()
  }, [])

  const scrollTo = (id) => document.querySelector(id)?.scrollIntoView({ behavior: 'smooth' })

  return (
    <section id="pricing" className="landing-section" style={{ background: 'linear-gradient(180deg, #0d1428 0%, #080c18 100%)', position: 'relative' }}>
      <div className="orb" style={{ width: 500, height: 500, top: '5%', right: '-200px', background: 'radial-gradient(circle, rgba(123,47,190,0.08) 0%, transparent 70%)' }} />

      <div className="landing-container">
        <div className="price-fade fade-up" style={{ textAlign: 'center', marginBottom: '4rem' }}>
          <p className="section-tag">Pricing</p>
          <div className="section-divider" style={{ margin: '0 auto 1.5rem' }} />
          <h2 className="section-title">
            Simple, <span className="gradient-text">Transparent Pricing</span>
          </h2>
          <p className="section-sub" style={{ margin: '0 auto', textAlign: 'center' }}>
            Start free and scale as you grow. No hidden fees, no lock-in contracts.
          </p>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1.5rem', alignItems: 'stretch' }}>
          {plans.map((plan, i) => (
            <div key={plan.name} className="price-fade fade-up l-card" style={{
              padding: '2.5rem 2rem',
              transitionDelay: `${i * 0.1}s`,
              position: 'relative',
              border: plan.popular ? '1.5px solid rgba(0,212,255,0.5)' : undefined,
              boxShadow: plan.popular ? '0 0 40px rgba(0,212,255,0.1)' : undefined,
              display: 'flex',
              flexDirection: 'column',
            }}>
              {plan.popular && (
                <div style={{ position: 'absolute', top: -12, left: '50%', transform: 'translateX(-50%)' }}>
                  <span className="popular-badge">Most Popular</span>
                </div>
              )}

              <h3 style={{ fontFamily: "'Space Grotesk', sans-serif", fontSize: '1.2rem', fontWeight: 700, color: '#e8f0fe', marginBottom: '0.5rem' }}>{plan.name}</h3>
              <div style={{ marginBottom: '1rem' }}>
                <span style={{
                  fontFamily: "'Orbitron', sans-serif",
                  fontSize: plan.price === 'Custom' ? '1.8rem' : '2.5rem',
                  fontWeight: 700,
                  background: 'linear-gradient(135deg, #00d4ff, #00ff88)',
                  WebkitBackgroundClip: 'text',
                  backgroundClip: 'text',
                  WebkitTextFillColor: 'transparent',
                }}>{plan.price}</span>
                <span style={{ color: '#8899bb', fontSize: '0.9rem', marginLeft: '0.25rem' }}>{plan.period}</span>
              </div>
              <p style={{ color: '#8899bb', fontSize: '0.9rem', lineHeight: 1.6, marginBottom: '1.5rem' }}>{plan.desc}</p>

              <ul style={{ listStyle: 'none', padding: 0, margin: 0, flex: 1 }}>
                {plan.features.map(f => (
                  <li key={f} style={{ color: '#ccd6e8', fontSize: '0.9rem', padding: '0.4rem 0', display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
                    <span style={{ color: '#00ff88', fontSize: '0.8rem' }}>✓</span>
                    {f}
                  </li>
                ))}
              </ul>

              <button
                onClick={() => scrollTo('#register')}
                className={plan.popular ? 'btn-primary-land' : 'btn-secondary-land'}
                style={{ width: '100%', justifyContent: 'center', marginTop: '1.5rem' }}
              >
                <span>{plan.cta} →</span>
              </button>
            </div>
          ))}
        </div>
      </div>

      <style>{`
        @media(max-width:900px){#pricing div[style*="repeat(3"]{grid-template-columns:1fr !important; max-width:420px; margin:0 auto}}
      `}</style>
    </section>
  )
}
