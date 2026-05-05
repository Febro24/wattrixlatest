import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { authAPI } from '../../services/api'

export default function RegisterSection() {
  const navigate = useNavigate()
  const [form, setForm] = useState({
    fullName: '', email: '', phone: '', password: '', confirmPassword: '',
    propertyType: 'residential', city: '', solarCapacity: '', agreed: false,
  })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [success, setSuccess] = useState(false)

  useEffect(() => {
    const els = document.querySelectorAll('.reg-fade')
    const obs = new IntersectionObserver(entries => {
      entries.forEach(e => { if (e.isIntersecting) e.target.classList.add('visible') })
    }, { threshold: 0.1 })
    els.forEach(el => obs.observe(el))
    return () => obs.disconnect()
  }, [])

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target
    setForm(f => ({ ...f, [name]: type === 'checkbox' ? checked : value }))
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    if (form.password !== form.confirmPassword) { setError('Passwords do not match'); return }
    if (!form.agreed) { setError('Please agree to the Terms & Conditions'); return }
    if (!form.fullName || !form.email || !form.password) { setError('Please fill in all required fields'); return }

    setLoading(true)
    try {
      await authAPI.signup(form.fullName, form.email, form.password, form.city || 'Not specified')
      setSuccess(true)
      setTimeout(() => navigate('/dashboard'), 2000)
    } catch (err) {
      setError(err.response?.data?.error || err.response?.data?.detail || 'Registration failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <section id="register" className="landing-section" style={{ background: 'linear-gradient(180deg, #080c18 0%, #0d1428 100%)', position: 'relative' }}>
      <div className="orb" style={{ width: 500, height: 500, top: '-100px', left: '-200px', background: 'radial-gradient(circle, rgba(0,255,136,0.08) 0%, transparent 70%)' }} />
      <div className="orb" style={{ width: 400, height: 400, bottom: '-100px', right: '-100px', background: 'radial-gradient(circle, rgba(0,212,255,0.06) 0%, transparent 70%)', animationDelay: '-5s' }} />

      <div className="landing-container">
        <div className="reg-fade fade-up" style={{ textAlign: 'center', marginBottom: '3rem' }}>
          <p className="section-tag">Get Started</p>
          <div className="section-divider" style={{ margin: '0 auto 1.5rem' }} />
          <h2 className="section-title">
            Join the <span className="gradient-text">Clean Energy Revolution</span>
          </h2>
          <p className="section-sub" style={{ margin: '0 auto', textAlign: 'center' }}>
            Register your home or business on WATTRIX today. Setup takes under 5 minutes and your first month is completely free.
          </p>
        </div>

        <div className="reg-fade fade-up" style={{ maxWidth: 680, margin: '0 auto' }}>
          <div className="l-card" style={{ padding: '2.5rem' }}>
            {success ? (
              <div style={{ textAlign: 'center', padding: '2rem' }}>
                <span style={{ fontSize: '3rem', display: 'block', marginBottom: '1rem' }}>🎉</span>
                <h3 style={{ fontFamily: "'Space Grotesk', sans-serif", fontSize: '1.4rem', color: '#00ff88', marginBottom: '0.5rem' }}>Account Created!</h3>
                <p style={{ color: '#8899bb' }}>Redirecting you to the dashboard...</p>
              </div>
            ) : (
              <form onSubmit={handleSubmit}>
                {error && (
                  <div style={{ background: 'rgba(255,80,80,0.1)', border: '1px solid rgba(255,80,80,0.3)', borderRadius: 12, padding: '0.75rem 1rem', marginBottom: '1.5rem', color: '#ff6b6b', fontSize: '0.9rem' }}>
                    {error}
                  </div>
                )}

                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                  <div className="land-form-group">
                    <label className="land-label">Full Name *</label>
                    <input className="land-input" name="fullName" value={form.fullName} onChange={handleChange} placeholder="Your full name" required />
                  </div>
                  <div className="land-form-group">
                    <label className="land-label">Email Address *</label>
                    <input className="land-input" name="email" type="email" value={form.email} onChange={handleChange} placeholder="hello@email.com" required />
                  </div>
                  <div className="land-form-group">
                    <label className="land-label">Phone Number</label>
                    <input className="land-input" name="phone" value={form.phone} onChange={handleChange} placeholder="+91 XXXXX XXXXX" />
                  </div>
                  <div className="land-form-group">
                    <label className="land-label">City / Location</label>
                    <input className="land-input" name="city" value={form.city} onChange={handleChange} placeholder="Your city" />
                  </div>
                  <div className="land-form-group">
                    <label className="land-label">Password *</label>
                    <input className="land-input" name="password" type="password" value={form.password} onChange={handleChange} placeholder="Create a password" required />
                  </div>
                  <div className="land-form-group">
                    <label className="land-label">Confirm Password *</label>
                    <input className="land-input" name="confirmPassword" type="password" value={form.confirmPassword} onChange={handleChange} placeholder="Confirm password" required />
                  </div>
                  <div className="land-form-group">
                    <label className="land-label">Property Type</label>
                    <select className="land-input land-select" name="propertyType" value={form.propertyType} onChange={handleChange}>
                      <option value="residential">Residential</option>
                      <option value="commercial">Commercial</option>
                      <option value="housing_society">Housing Society</option>
                      <option value="business">Business</option>
                    </select>
                  </div>
                  <div className="land-form-group">
                    <label className="land-label">Solar Capacity (kW)</label>
                    <input className="land-input" name="solarCapacity" value={form.solarCapacity} onChange={handleChange} placeholder="e.g. 5" type="number" />
                  </div>
                </div>

                <div style={{ marginTop: '1rem', marginBottom: '1.5rem', display: 'flex', alignItems: 'flex-start', gap: '0.6rem' }}>
                  <input type="checkbox" id="agree-terms" name="agreed" checked={form.agreed} onChange={handleChange} style={{ marginTop: 4, accentColor: '#00d4ff' }} />
                  <label htmlFor="agree-terms" style={{ color: '#8899bb', fontSize: '0.85rem', lineHeight: 1.5, cursor: 'pointer' }}>
                    I agree to the <a href="#" style={{ color: '#00d4ff', textDecoration: 'none' }}>Terms & Conditions</a> and <a href="#" style={{ color: '#00d4ff', textDecoration: 'none' }}>Privacy Policy</a>
                  </label>
                </div>

                <button type="submit" className="btn-primary-land" disabled={loading} style={{ width: '100%', justifyContent: 'center', padding: '1rem', fontSize: '1rem', opacity: loading ? 0.7 : 1 }}>
                  <span>{loading ? 'Creating Account...' : 'Create My Account →'}</span>
                </button>

                <p style={{ textAlign: 'center', marginTop: '1.25rem', color: '#8899bb', fontSize: '0.9rem' }}>
                  Already have an account?{' '}
                  <a href="/login" style={{ color: '#00d4ff', textDecoration: 'none', fontWeight: 600 }}>Log In →</a>
                </p>
              </form>
            )}
          </div>
        </div>
      </div>

      <style>{`
        @media(max-width:600px){
          #register form div[style*="grid-template-columns: 1fr 1fr"]{grid-template-columns:1fr !important}
        }
      `}</style>
    </section>
  )
}
