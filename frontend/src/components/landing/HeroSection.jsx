import { useEffect, useRef, useState } from 'react'

const stats = [
  { value: 1200, suffix: 'MWh+', label: 'Energy Traded' },
  { value: 500, suffix: '+', label: 'Active Prosumers' },
  { value: 10000, suffix: '+', label: 'Smart Contracts' },
  { value: 640, suffix: 'T', label: 'CO₂ Saved' },
]

function Counter({ target, suffix, duration = 2000 }) {
  const [count, setCount] = useState(0)
  const ref = useRef(null)
  const started = useRef(false)
  useEffect(() => {
    const obs = new IntersectionObserver(([e]) => {
      if (e.isIntersecting && !started.current) {
        started.current = true
        const t0 = performance.now()
        const tick = (now) => {
          const p = Math.min((now - t0) / duration, 1)
          setCount(Math.floor(p * target))
          if (p < 1) requestAnimationFrame(tick)
        }
        requestAnimationFrame(tick)
      }
    }, { threshold: 0.5 })
    if (ref.current) obs.observe(ref.current)
    return () => obs.disconnect()
  }, [target, duration])
  return <span ref={ref}>{count.toLocaleString()}{suffix}</span>
}

function ParticleCanvas() {
  const canvasRef = useRef(null)
  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return
    const ctx = canvas.getContext('2d')
    let w = canvas.width = window.innerWidth
    let h = canvas.height = window.innerHeight
    const pts = Array.from({ length: 80 }, () => ({
      x: Math.random() * w, y: Math.random() * h,
      vx: (Math.random() - 0.5) * 0.4, vy: (Math.random() - 0.5) * 0.4,
      r: Math.random() * 2 + 0.5, color: Math.random() > 0.5 ? '#00d4ff' : '#00ff88',
    }))
    let raf
    const draw = () => {
      ctx.clearRect(0, 0, w, h)
      pts.forEach(p => {
        p.x += p.vx; p.y += p.vy
        if (p.x < 0) p.x = w; if (p.x > w) p.x = 0
        if (p.y < 0) p.y = h; if (p.y > h) p.y = 0
        ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2)
        ctx.fillStyle = p.color; ctx.globalAlpha = 0.5; ctx.fill(); ctx.globalAlpha = 1
      })
      pts.forEach((p, i) => {
        for (let j = i + 1; j < pts.length; j++) {
          const q = pts[j], d = Math.hypot(p.x - q.x, p.y - q.y)
          if (d < 120) {
            ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(q.x, q.y)
            ctx.strokeStyle = `rgba(0,212,255,${0.1 * (1 - d / 120)})`
            ctx.lineWidth = 0.5; ctx.stroke()
          }
        }
      })
      raf = requestAnimationFrame(draw)
    }
    draw()
    const onResize = () => { w = canvas.width = window.innerWidth; h = canvas.height = window.innerHeight }
    window.addEventListener('resize', onResize)
    return () => { cancelAnimationFrame(raf); window.removeEventListener('resize', onResize) }
  }, [])
  return <canvas ref={canvasRef} style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', pointerEvents: 'none', zIndex: 1 }} />
}

export default function HeroSection() {
  const scroll = id => document.querySelector(id)?.scrollIntoView({ behavior: 'smooth' })

  return (
    <section id="hero" style={{
      position: 'relative', minHeight: '100vh', display: 'flex', alignItems: 'center',
      overflow: 'hidden', background: 'linear-gradient(180deg,#080c18 0%,#0d1428 60%,#080c18 100%)',
    }}>
      <ParticleCanvas />
      <div style={{ position:'absolute',inset:0,zIndex:0, backgroundImage:'linear-gradient(rgba(0,212,255,0.04) 1px,transparent 1px),linear-gradient(90deg,rgba(0,212,255,0.04) 1px,transparent 1px)', backgroundSize:'60px 60px' }} />
      <div className="orb" style={{ width:600,height:600,top:'-200px',left:'-200px', background:'radial-gradient(circle,rgba(0,212,255,0.12) 0%,transparent 70%)' }} />
      <div className="orb" style={{ width:500,height:500,bottom:'-150px',right:'-100px', background:'radial-gradient(circle,rgba(0,255,136,0.1) 0%,transparent 70%)', animationDelay:'-4s' }} />

      <div className="landing-container" style={{ position:'relative',zIndex:2,padding:'8rem 2rem 4rem', display:'grid',gridTemplateColumns:'1fr 1fr',gap:'4rem',alignItems:'center' }}>
        <div>
          <h1 className="display-heading" style={{ fontSize:'clamp(2.2rem,5vw,4rem)',marginBottom:'1.5rem',lineHeight:1.08 }}>
            <span style={{ color:'#e8f0fe' }}>Trade Your</span>{' '}
            <span className="gradient-text">Surplus Solar</span><br />
            <span style={{ color:'#e8f0fe' }}>Energy.</span>{' '}
            <span className="glow-blue">Instantly.</span>
          </h1>
          <p style={{ fontSize:'1.1rem',color:'#8899bb',lineHeight:1.7,marginBottom:'2.5rem',maxWidth:'520px' }}>
            WATTRIX is the world's first AI-powered, blockchain-secured peer-to-peer energy trading platform — connecting solar prosumers with buyers in real time, with zero middlemen.
          </p>
          <div style={{ display:'flex',gap:'1rem',flexWrap:'wrap',marginBottom:'3rem' }}>
            <button className="btn-primary-land" onClick={() => scroll('#register')}><span>⚡ Start Trading Energy</span></button>
            <button className="btn-secondary-land" onClick={() => scroll('#how-it-works')}><span>See How It Works ↓</span></button>
          </div>
          <div style={{ display:'grid',gridTemplateColumns:'repeat(2,1fr)',gap:'1rem' }}>
            {stats.map(s => (
              <div key={s.label} className="stat-card">
                <span className="stat-number"><Counter target={s.value} suffix={s.suffix} /></span>
                <span className="stat-label">{s.label}</span>
              </div>
            ))}
          </div>
        </div>

        {/* 3D Visual */}
        <div style={{ display:'flex',flexDirection:'column',justifyContent:'center',alignItems:'center',gap:'3rem' }}>
          <div style={{ width:380,height:380,position:'relative',animation:'float-visual 6s ease-in-out infinite' }}>
            <div style={{ position:'absolute',inset:-40,background:'radial-gradient(circle,rgba(0,212,255,0.1) 0%,transparent 70%)',borderRadius:'50%' }} />
            <div style={{ position:'absolute',top:'50%',left:'50%',transform:'translate(-50%,-50%)',width:160,height:160,borderRadius:'50%',background:'radial-gradient(circle at 35% 35%,rgba(0,212,255,0.9) 0%,rgba(0,255,136,0.6) 40%,rgba(123,47,190,0.7) 80%)',boxShadow:'0 0 60px rgba(0,212,255,0.5),0 0 120px rgba(0,212,255,0.2)',display:'flex',alignItems:'center',justifyContent:'center',zIndex:3 }}>
              <span style={{ fontSize:'3.5rem',filter:'drop-shadow(0 0 20px rgba(255,255,255,0.8))' }}>⚡</span>
            </div>
            <div style={{ position:'absolute',inset:'10%',borderRadius:'50%',border:'2px solid rgba(0,212,255,0.4)',borderTopColor:'#00d4ff',transform:'rotateX(70deg)',animation:'ring-rotate 8s linear infinite',boxShadow:'0 0 15px rgba(0,212,255,0.3)' }}>
              <div style={{ position:'absolute',top:-6,left:'50%',transform:'translateX(-50%)',width:12,height:12,borderRadius:'50%',background:'#00d4ff',boxShadow:'0 0 15px #00d4ff' }} />
            </div>
            <div style={{ position:'absolute',inset:'3%',borderRadius:'50%',border:'1.5px solid rgba(0,255,136,0.3)',borderRightColor:'#00ff88',animation:'ring-rotate-rev 12s linear infinite' }}>
              <div style={{ position:'absolute',bottom:-5,right:'25%',width:10,height:10,borderRadius:'50%',background:'#00ff88',boxShadow:'0 0 12px #00ff88' }} />
            </div>
            {[{angle:30,r:160,label:'🏠',color:'#00d4ff'},{angle:150,r:160,label:'🏡',color:'#00ff88'},{angle:270,r:160,label:'🏘️',color:'#7b2fbe'},{angle:90,r:155,label:'☀️',color:'#ffcc00'}].map((n,i) => {
              const rad = n.angle * Math.PI / 180
              return (
                <div key={i} style={{ position:'absolute',left:190+n.r*Math.cos(rad)-28,top:190+n.r*Math.sin(rad)-28,width:56,height:56,borderRadius:'50%',background:'rgba(8,12,24,0.9)',border:`2px solid ${n.color}`,boxShadow:`0 0 16px ${n.color}60`,display:'flex',alignItems:'center',justifyContent:'center',fontSize:'1.5rem',zIndex:2 }}>{n.label}</div>
              )
            })}
          </div>
          <div style={{ display:'inline-flex',alignItems:'center',gap:'0.5rem',background:'rgba(0,212,255,0.08)',border:'1px solid rgba(0,212,255,0.2)',borderRadius:'50px',padding:'0.4rem 1rem',fontSize:'0.8rem',color:'#00d4ff',fontFamily:"'Space Grotesk',sans-serif",letterSpacing:'0.1em',textTransform:'uppercase' }}>
            <span style={{ width:6,height:6,borderRadius:'50%',background:'#00ff88',animation:'pulse 2s infinite',display:'inline-block' }} />
            AI-Powered Energy Trading Platform
          </div>
        </div>
      </div>

      <div style={{ position:'absolute',bottom:'2rem',left:'50%',transform:'translateX(-50%)',zIndex:2,display:'flex',flexDirection:'column',alignItems:'center',gap:'0.5rem',color:'#8899bb',fontSize:'0.75rem',letterSpacing:'0.1em',cursor:'pointer',animation:'orb-float 2s ease-in-out infinite' }} onClick={() => scroll('#about')}>
        <span>SCROLL</span>
        <div style={{ width:24,height:38,border:'2px solid rgba(0,212,255,0.3)',borderRadius:12,display:'flex',justifyContent:'center',paddingTop:'6px' }}>
          <div style={{ width:4,height:8,background:'#00d4ff',borderRadius:2,animation:'scroll-dot 1.5s ease-in-out infinite' }} />
        </div>
      </div>

      <style>{`
        @keyframes pulse{0%,100%{opacity:1;transform:scale(1)}50%{opacity:0.5;transform:scale(0.8)}}
        @keyframes scroll-dot{0%{transform:translateY(0);opacity:1}100%{transform:translateY(14px);opacity:0}}
        @keyframes ring-rotate{from{transform:rotateX(70deg) rotateZ(0deg)}to{transform:rotateX(70deg) rotateZ(360deg)}}
        @keyframes ring-rotate-rev{from{transform:rotateX(70deg) rotateZ(0deg)}to{transform:rotateX(70deg) rotateZ(-360deg)}}
        @keyframes float-visual{0%,100%{transform:translateY(0)}50%{transform:translateY(-20px)}}
        @media(max-width:900px){#hero .landing-container{grid-template-columns:1fr !important}}
      `}</style>
    </section>
  )
}
