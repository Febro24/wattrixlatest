import logoImg from '../../assets/wattrix-logo.png'

export default function LandingFooter() {
  return (
    <footer style={{
      background: '#060a14',
      borderTop: '1px solid rgba(0,212,255,0.1)',
      padding: '1.5rem 2rem',
      position: 'relative',
    }}>
      <div className="landing-container" style={{
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        flexWrap: 'wrap',
        gap: '1rem',
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <img src={logoImg} alt="WATTRIX" style={{ height: 24, filter: 'drop-shadow(0 0 6px rgba(0,212,255,0.4))' }} />
          <span style={{
            fontFamily: "'Orbitron', sans-serif", fontWeight: 700, fontSize: '0.9rem',
            background: 'linear-gradient(135deg, #00d4ff, #00ff88)',
            WebkitBackgroundClip: 'text', backgroundClip: 'text', WebkitTextFillColor: 'transparent',
          }}>WATTRIX</span>
        </div>

        <div style={{
          display: 'flex',
          alignItems: 'center',
          flexWrap: 'wrap',
          gap: '1.5rem',
        }}>
          <p style={{ color: '#556688', fontSize: '0.8rem', margin: 0 }}>
            © 2026 WATTRIX. All rights reserved.
          </p>
          <p style={{ color: '#556688', fontSize: '0.8rem', margin: 0, display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
            Built with ⚡ for sustainable energy trading
          </p>
        </div>
      </div>
    </footer>
  )
}
