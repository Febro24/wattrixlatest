import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import logoImg from '../../assets/wattrix-logo.png'

const navLinks = [
  { label: 'About', href: '#about' },
  { label: 'Services', href: '#services' },
  { label: 'How It Works', href: '#how-it-works' },
  { label: 'Pricing', href: '#pricing' },
  { label: 'Contact', href: '#contact' },
]

export default function LandingNav() {
  const [scrolled, setScrolled] = useState(false)
  const [menuOpen, setMenuOpen] = useState(false)

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 30)
    window.addEventListener('scroll', onScroll)
    return () => window.removeEventListener('scroll', onScroll)
  }, [])

  const handleNavClick = (e, href) => {
    e.preventDefault()
    setMenuOpen(false)
    const target = document.querySelector(href)
    if (target) target.scrollIntoView({ behavior: 'smooth' })
  }

  return (
    <nav id="landing-nav" style={{
      position: 'fixed',
      top: 0, left: 0, right: 0,
      zIndex: 1000,
      padding: scrolled ? '0.6rem 2rem' : '1rem 2rem',
      background: scrolled
        ? 'rgba(8, 12, 24, 0.92)'
        : 'transparent',
      backdropFilter: scrolled ? 'blur(20px)' : 'none',
      borderBottom: scrolled ? '1px solid rgba(0,212,255,0.12)' : 'none',
      transition: 'all 0.35s ease',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'space-between',
    }}>
      {/* Logo */}
      <a href="#" onClick={e => { e.preventDefault(); window.scrollTo({ top: 0, behavior: 'smooth' }) }}
        style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', textDecoration: 'none' }}>
        <img src={logoImg} alt="WATTRIX Logo" style={{ height: 36, width: 'auto', filter: 'drop-shadow(0 0 8px rgba(0,212,255,0.5))' }} />
        <span style={{
          fontFamily: "'Orbitron', sans-serif",
          fontWeight: 700,
          fontSize: '1.1rem',
          background: 'linear-gradient(135deg, #00d4ff, #00ff88)',
          WebkitBackgroundClip: 'text',
          backgroundClip: 'text',
          WebkitTextFillColor: 'transparent',
        }}>WATTRIX</span>
      </a>

      {/* Desktop Links */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.25rem' }} className="desktop-nav">
        {navLinks.map(link => (
          <a key={link.label} href={link.href}
            onClick={e => handleNavClick(e, link.href)}
            style={{
              color: '#8899bb',
              fontFamily: "'Space Grotesk', sans-serif",
              fontWeight: 500,
              fontSize: '0.9rem',
              textDecoration: 'none',
              padding: '0.5rem 0.9rem',
              borderRadius: '8px',
              transition: 'all 0.25s',
            }}
            onMouseEnter={e => { e.target.style.color = '#00d4ff'; e.target.style.background = 'rgba(0,212,255,0.07)' }}
            onMouseLeave={e => { e.target.style.color = '#8899bb'; e.target.style.background = 'transparent' }}
          >{link.label}</a>
        ))}
        <div style={{ width: 1, height: 20, background: 'rgba(0,212,255,0.2)', margin: '0 0.5rem' }} />
        <Link to="/login" style={{
          color: '#00d4ff',
          fontFamily: "'Space Grotesk', sans-serif",
          fontWeight: 600,
          fontSize: '0.9rem',
          textDecoration: 'none',
          padding: '0.5rem 0.9rem',
          borderRadius: '8px',
          transition: 'all 0.25s',
        }}
          onMouseEnter={e => e.target.style.background = 'rgba(0,212,255,0.1)'}
          onMouseLeave={e => e.target.style.background = 'transparent'}
        >Log In</Link>
        <a href="#register"
          onClick={e => handleNavClick(e, '#register')}
          className="btn-primary-land"
          style={{ padding: '0.6rem 1.5rem', fontSize: '0.875rem' }}>
          <span>Get Started →</span>
        </a>
      </div>

      {/* Mobile Hamburger */}
      <button
        id="nav-hamburger"
        onClick={() => setMenuOpen(!menuOpen)}
        style={{
          display: 'none',
          background: 'none',
          border: 'none',
          cursor: 'pointer',
          padding: '0.5rem',
          flexDirection: 'column',
          gap: '5px',
        }}
        className="hamburger-btn"
        aria-label="Toggle menu"
      >
        {[0, 1, 2].map(i => (
          <span key={i} style={{
            display: 'block',
            width: 24, height: 2,
            background: '#00d4ff',
            borderRadius: 2,
            transition: 'all 0.3s',
            transform: menuOpen && i === 0 ? 'rotate(45deg) translate(5px,5px)'
              : menuOpen && i === 2 ? 'rotate(-45deg) translate(5px,-5px)'
              : 'none',
            opacity: menuOpen && i === 1 ? 0 : 1,
          }} />
        ))}
      </button>

      {/* Mobile Menu */}
      {menuOpen && (
        <div style={{
          position: 'fixed',
          top: '60px', left: 0, right: 0,
          background: 'rgba(8,12,24,0.97)',
          backdropFilter: 'blur(20px)',
          borderBottom: '1px solid rgba(0,212,255,0.15)',
          padding: '1.5rem',
          display: 'flex',
          flexDirection: 'column',
          gap: '0.5rem',
          zIndex: 999,
        }}>
          {navLinks.map(link => (
            <a key={link.label} href={link.href}
              onClick={e => handleNavClick(e, link.href)}
              style={{
                color: '#e8f0fe',
                fontFamily: "'Space Grotesk', sans-serif",
                fontWeight: 500,
                textDecoration: 'none',
                padding: '0.75rem 1rem',
                borderRadius: '10px',
                display: 'block',
                transition: 'background 0.2s',
              }}
            >{link.label}</a>
          ))}
          <a href="#register" onClick={e => handleNavClick(e, '#register')}
            className="btn-primary-land" style={{ textAlign: 'center', marginTop: '0.5rem' }}>
            <span>Get Started →</span>
          </a>
        </div>
      )}

      <style>{`
        @media (max-width: 768px) {
          .desktop-nav { display: none !important; }
          .hamburger-btn { display: flex !important; }
        }
      `}</style>
    </nav>
  )
}
