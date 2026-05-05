import { useEffect, useState } from 'react'

const testimonials = [
  { name: 'Navaneetha', role: 'Solar Prosumer', location: 'Bangalore', quote: 'I used to export my surplus energy for nothing. With WATTRIX, I earn ₹3,200 a month from energy I was just wasting. The dashboard is incredible!', avatar: '👨‍💻' },
  { name: 'Feba', role: 'Homeowner', location: 'Chennai', quote: 'The AI forecast is scary accurate. It predicted my surplus at 2 PM yesterday — and it was spot on. Trading energy has never been this easy.', avatar: '👩‍🔬' },
  { name: 'Nimmy', role: 'Community Manager', location: 'Pune', quote: 'We connected our 12 homes on WATTRIX and cut our community energy bill by 38% in the first quarter. The blockchain settlement is seamless.', avatar: '👩‍💼' },
  { name: 'Anu', role: 'Tech Enthusiast', location: 'Kochi', quote: 'Finally a platform that combines blockchain and AI for real impact. The smart contracts give me complete trust in every transaction.', avatar: '👨‍🚀' },
]

export default function TestimonialsSection() {
  const [active, setActive] = useState(0)

  useEffect(() => {
    const timer = setInterval(() => setActive(a => (a + 1) % testimonials.length), 5000)
    return () => clearInterval(timer)
  }, [])

  useEffect(() => {
    const els = document.querySelectorAll('.test-fade')
    const obs = new IntersectionObserver(entries => {
      entries.forEach(e => { if (e.isIntersecting) e.target.classList.add('visible') })
    }, { threshold: 0.1 })
    els.forEach(el => obs.observe(el))
    return () => obs.disconnect()
  }, [])

  return (
    <section id="testimonials" className="landing-section" style={{ background: 'linear-gradient(180deg, #080c18 0%, #0a1020 100%)', position: 'relative' }}>
      <div className="orb" style={{ width: 400, height: 400, top: '20%', left: '-150px', background: 'radial-gradient(circle, rgba(0,212,255,0.06) 0%, transparent 70%)' }} />

      <div className="landing-container">
        <div className="test-fade fade-up" style={{ textAlign: 'center', marginBottom: '3.5rem' }}>
          <p className="section-tag">Testimonials</p>
          <div className="section-divider" style={{ margin: '0 auto 1.5rem' }} />
          <h2 className="section-title">
            What Our <span className="gradient-text">Prosumers Say</span>
          </h2>
        </div>

        {/* Desktop grid */}
        <div className="test-grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '1.5rem' }}>
          {testimonials.map((t, i) => (
            <div key={t.name} className="test-fade fade-up l-card" style={{ padding: '2rem', transitionDelay: `${i * 0.1}s` }}>
              <span className="quote-mark">"</span>
              <p style={{ color: '#ccd6e8', fontSize: '0.95rem', lineHeight: 1.8, marginBottom: '1.5rem', fontStyle: 'italic' }}>
                {t.quote}
              </p>
              <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', borderTop: '1px solid rgba(0,212,255,0.1)', paddingTop: '1rem' }}>
                <div style={{
                  width: 48, height: 48, borderRadius: '50%',
                  background: 'linear-gradient(135deg, rgba(0,212,255,0.2), rgba(0,255,136,0.15))',
                  border: '2px solid rgba(0,212,255,0.3)',
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                  fontSize: '1.4rem',
                }}>
                  {t.avatar}
                </div>
                <div>
                  <p style={{ fontFamily: "'Space Grotesk', sans-serif", fontWeight: 700, color: '#e8f0fe', margin: 0, fontSize: '0.95rem' }}>{t.name}</p>
                  <p style={{ color: '#8899bb', fontSize: '0.8rem', margin: 0 }}>{t.role} · {t.location}</p>
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* Dot indicators for mobile carousel */}
        <div className="test-dots" style={{ display: 'none', justifyContent: 'center', gap: '0.5rem', marginTop: '1.5rem' }}>
          {testimonials.map((_, i) => (
            <button key={i} onClick={() => setActive(i)} style={{
              width: i === active ? 24 : 8, height: 8,
              borderRadius: 4,
              background: i === active ? '#00d4ff' : 'rgba(0,212,255,0.3)',
              border: 'none', cursor: 'pointer',
              transition: 'all 0.3s',
            }} />
          ))}
        </div>
      </div>

      <style>{`
        @media(max-width:768px){
          .test-grid{grid-template-columns:1fr !important}
          .test-dots{display:flex !important}
        }
      `}</style>
    </section>
  )
}
