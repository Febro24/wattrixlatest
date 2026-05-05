import { useState, useEffect } from 'react'

export default function ContactSection() {
  const [form, setForm] = useState({ name: '', email: '', phone: '', org: '', subject: 'general', message: '' })
  const [sent, setSent] = useState(false)

  useEffect(() => {
    const els = document.querySelectorAll('.contact-fade')
    const obs = new IntersectionObserver(entries => {
      entries.forEach(e => { if (e.isIntersecting) e.target.classList.add('visible') })
    }, { threshold: 0.1 })
    els.forEach(el => obs.observe(el))
    return () => obs.disconnect()
  }, [])

  const handleChange = (e) => {
    const { name, value } = e.target
    setForm(f => ({ ...f, [name]: value }))
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    // For now, just simulate send
    setSent(true)
    setTimeout(() => setSent(false), 4000)
    setForm({ name: '', email: '', phone: '', org: '', subject: 'general', message: '' })
  }

  return (
    <section id="contact" className="landing-section grid-bg" style={{ background: 'linear-gradient(180deg, #0a1020 0%, #080c18 100%)', position: 'relative' }}>
      <div className="orb" style={{ width: 500, height: 500, bottom: '-100px', left: '-200px', background: 'radial-gradient(circle, rgba(0,255,136,0.06) 0%, transparent 70%)' }} />

      <div className="landing-container">
        <div className="contact-fade fade-up" style={{ textAlign: 'center', marginBottom: '3.5rem' }}>
          <p className="section-tag">Contact Us</p>
          <div className="section-divider" style={{ margin: '0 auto 1.5rem' }} />
          <h2 className="section-title">
            Get in <span className="gradient-text">Touch</span>
          </h2>
          <p className="section-sub" style={{ margin: '0 auto', textAlign: 'center' }}>
            Have a question or want to partner with us? We'd love to hear from you.
          </p>
        </div>

        <div className="contact-fade fade-up" style={{ display: 'grid', gridTemplateColumns: '1fr 380px', gap: '2rem', alignItems: 'start' }}>
          {/* Form */}
          <div className="l-card" style={{ padding: '2.5rem' }}>
            {sent ? (
              <div style={{ textAlign: 'center', padding: '2rem' }}>
                <span style={{ fontSize: '3rem', display: 'block', marginBottom: '1rem' }}>✉️</span>
                <h3 style={{ fontFamily: "'Space Grotesk', sans-serif", fontSize: '1.3rem', color: '#00ff88', marginBottom: '0.5rem' }}>Message Sent!</h3>
                <p style={{ color: '#8899bb' }}>We'll get back to you within 24 hours.</p>
              </div>
            ) : (
              <form onSubmit={handleSubmit}>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                  <div className="land-form-group">
                    <label className="land-label">Full Name *</label>
                    <input className="land-input" name="name" value={form.name} onChange={handleChange} placeholder="Your name" required />
                  </div>
                  <div className="land-form-group">
                    <label className="land-label">Email Address *</label>
                    <input className="land-input" name="email" type="email" value={form.email} onChange={handleChange} placeholder="your@email.com" required />
                  </div>
                  <div className="land-form-group">
                    <label className="land-label">Phone Number</label>
                    <input className="land-input" name="phone" value={form.phone} onChange={handleChange} placeholder="+91 XXXXX XXXXX" />
                  </div>
                  <div className="land-form-group">
                    <label className="land-label">Organisation</label>
                    <input className="land-input" name="org" value={form.org} onChange={handleChange} placeholder="Company name" />
                  </div>
                </div>
                <div className="land-form-group">
                  <label className="land-label">Subject</label>
                  <select className="land-input land-select" name="subject" value={form.subject} onChange={handleChange}>
                    <option value="general">General Enquiry</option>
                    <option value="partnership">Partnership</option>
                    <option value="support">Technical Support</option>
                    <option value="press">Press & Media</option>
                    <option value="other">Other</option>
                  </select>
                </div>
                <div className="land-form-group">
                  <label className="land-label">Message *</label>
                  <textarea className="land-input" name="message" value={form.message} onChange={handleChange} placeholder="Tell us how we can help..." required rows={5} style={{ resize: 'vertical', minHeight: 100 }} />
                </div>
                <button type="submit" className="btn-primary-land" style={{ width: '100%', justifyContent: 'center', padding: '1rem', fontSize: '1rem' }}>
                  <span>Send Message →</span>
                </button>
              </form>
            )}
          </div>

          {/* Info panel */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
            {[
              { icon: '📧', label: 'Email', value: 'hello@wattrix.io', href: 'mailto:hello@wattrix.io' },
              { icon: '📞', label: 'Phone', value: '+91 98765 43210', href: 'tel:+919876543210' },
              { icon: '📍', label: 'Address', value: 'Bangalore, India' },
              { icon: '🕐', label: 'Support Hours', value: 'Mon–Fri, 9 AM – 6 PM IST' },
            ].map(item => (
              <div key={item.label} className="l-card" style={{ padding: '1.25rem 1.5rem', display: 'flex', alignItems: 'center', gap: '1rem' }}>
                <div style={{
                  width: 44, height: 44, borderRadius: 12,
                  background: 'rgba(0,212,255,0.08)',
                  border: '1px solid rgba(0,212,255,0.15)',
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                  fontSize: '1.2rem', flexShrink: 0,
                }}>{item.icon}</div>
                <div>
                  <p style={{ color: '#8899bb', fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.1em', margin: 0, marginBottom: '0.15rem' }}>{item.label}</p>
                  {item.href ? (
                    <a href={item.href} style={{ color: '#e8f0fe', textDecoration: 'none', fontWeight: 500, fontSize: '0.95rem' }}>{item.value}</a>
                  ) : (
                    <p style={{ color: '#e8f0fe', margin: 0, fontWeight: 500, fontSize: '0.95rem' }}>{item.value}</p>
                  )}
                </div>
              </div>
            ))}

            {/* Social */}
            <div className="l-card" style={{ padding: '1.25rem 1.5rem' }}>
              <p style={{ color: '#8899bb', fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.1em', marginBottom: '0.75rem' }}>Follow Us</p>
              <div style={{ display: 'flex', gap: '0.75rem' }}>
                {[
                  { name: 'LinkedIn', icon: <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z"></path><rect x="2" y="9" width="4" height="12"></rect><circle cx="4" cy="4" r="2"></circle></svg> },
                  { name: 'Twitter/X', icon: <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M22 4s-.7 2.1-2 3.4c1.6 10-9.4 17.3-18 11.6 2.2.1 4.4-.6 6-2C3 15.5.5 9.6 3 5c2.2 2.6 5.6 4.1 9 4-.9-4.2 4-6.6 7-3.8 1.1 0 3-1.2 3-1.2z"></path></svg> },
                  { name: 'GitHub', icon: <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M15 22v-4a4.8 4.8 0 0 0-1-3.5c3 0 6-2 6-5.5.08-1.25-.27-2.48-1-3.5.28-1.15.28-2.35 0-3.5 0 0-1 0-3 1.5-2.64-.5-5.36-.5-8 0C6 2 5 2 5 2c-.3 1.15-.3 2.35 0 3.5A5.403 5.403 0 0 0 4 9c0 3.5 3 5.5 6 5.5-.39.49-.68 1.05-.85 1.65-.17.6-.22 1.23-.15 1.85v4"></path><path d="M9 18c-4.51 2-5-2-7-2"></path></svg> },
                  { name: 'Instagram', icon: <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><rect x="2" y="2" width="20" height="20" rx="5" ry="5"></rect><path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"></path><line x1="17.5" y1="6.5" x2="17.51" y2="6.5"></line></svg> }
                ].map(social => (
                  <a key={social.name} href="#" style={{
                    width: 40, height: 40, borderRadius: 10,
                    background: 'rgba(0,212,255,0.08)',
                    border: '1px solid rgba(0,212,255,0.15)',
                    display: 'flex', alignItems: 'center', justifyContent: 'center',
                    color: '#00d4ff', fontSize: '1rem', textDecoration: 'none',
                    transition: 'all 0.25s',
                  }}
                    onMouseEnter={e => { e.currentTarget.style.background = 'rgba(0,212,255,0.2)'; e.currentTarget.style.transform = 'translateY(-2px)' }}
                    onMouseLeave={e => { e.currentTarget.style.background = 'rgba(0,212,255,0.08)'; e.currentTarget.style.transform = 'translateY(0)' }}
                    aria-label={social.name}
                  >
                    {social.icon}
                  </a>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>

      <style>{`
        @media(max-width:900px){
          #contact div[style*="1fr 380px"]{grid-template-columns:1fr !important}
        }
        @media(max-width:600px){
          #contact form div[style*="1fr 1fr"]{grid-template-columns:1fr !important}
        }
      `}</style>
    </section>
  )
}
