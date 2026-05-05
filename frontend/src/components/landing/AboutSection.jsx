import { useEffect, useRef } from 'react'

const values = [
  { icon: '🔒', title: 'Trustless & Secure', desc: 'Every trade is governed by an audited Solidity smart contract on Polygon — no middlemen, no disputes, no delays.', color: '#00d4ff', boxClass: 'icon-box-blue' },
  { icon: '♻️', title: 'Built for the Planet', desc: 'We exist to accelerate the transition to 100% renewable energy, one household at a time, reducing carbon footprints across communities.', color: '#00ff88', boxClass: 'icon-box-green' },
  { icon: '🤖', title: 'AI at the Core', desc: 'Our LSTM forecasting engine predicts your energy generation & consumption 24 hours ahead so you always trade at the right time.', color: '#7b2fbe', boxClass: 'icon-box-purple' },
]

function useFadeUp(selector) {
  useEffect(() => {
    const els = document.querySelectorAll(selector)
    const obs = new IntersectionObserver(entries => {
      entries.forEach(e => { if (e.isIntersecting) e.target.classList.add('visible') })
    }, { threshold: 0.15 })
    els.forEach(el => obs.observe(el))
    return () => obs.disconnect()
  }, [selector])
}

export default function AboutSection() {
  useFadeUp('.about-fade')

  return (
    <section id="about" className="landing-section" style={{ background: 'linear-gradient(180deg, #080c18 0%, #0a1020 100%)' }}>
      <div className="orb" style={{ width:400,height:400,top:'10%',right:'-100px',background:'radial-gradient(circle,rgba(0,255,136,0.07) 0%,transparent 70%)',position:'absolute',pointerEvents:'none' }} />

      <div className="landing-container">
        {/* Header */}
        <div className="about-fade fade-up" style={{ textAlign:'center',marginBottom:'4rem' }}>
          <p className="section-tag">Who We Are</p>
          <div className="section-divider" style={{ margin:'0 auto 1.5rem' }} />
          <h2 className="section-title" style={{ textAlign:'center' }}>
            Powering the Future,<br />
            <span className="gradient-text">One Trade at a Time</span>
          </h2>
          <p className="section-sub" style={{ margin:'0 auto',textAlign:'center' }}>
            WATTRIX was born from a simple idea: <strong style={{ color:'#e8f0fe' }}>your rooftop solar panel shouldn't stop generating value at your meter.</strong>
          </p>
        </div>

        {/* Story block */}
        <div className="about-fade fade-up l-card" style={{ padding:'2.5rem',marginBottom:'3rem', display:'grid',gridTemplateColumns:'1fr 1fr',gap:'3rem',alignItems:'center' }}>
          <div>
            <h3 style={{ fontFamily:"'Space Grotesk',sans-serif",fontSize:'1.4rem',fontWeight:700,color:'#e8f0fe',marginBottom:'1rem' }}>
              Our Story
            </h3>
            <p style={{ color:'#8899bb',lineHeight:1.8,marginBottom:'1rem' }}>
              We built an intelligent, decentralised platform where homeowners, businesses, and communities can seamlessly trade surplus renewable energy — without banks, without brokers, without delays.
            </p>
            <p style={{ color:'#8899bb',lineHeight:1.8 }}>
              Powered by <span style={{ color:'#00d4ff' }}>Polygon blockchain smart contracts</span>, <span style={{ color:'#00ff88' }}>LSTM-based AI forecasting</span>, and a <span style={{ color:'#7b2fbe' }}>real-time trading dashboard</span>, WATTRIX makes clean energy trading as simple as sending a message.
            </p>
          </div>
          <div style={{ display:'grid',gap:'1rem' }}>
            {[['🌍','Mission','Democratise clean energy trading for everyone, everywhere.'],
              ['🔬','Vision','A world where every solar home earns from its surplus energy.'],
              ['💡','Innovation','Combining AI, blockchain, and IoT into one seamless platform.']
            ].map(([icon,title,text]) => (
              <div key={title} style={{ display:'flex',gap:'1rem',alignItems:'flex-start',padding:'1rem',background:'rgba(0,212,255,0.04)',borderRadius:12,border:'1px solid rgba(0,212,255,0.1)' }}>
                <span style={{ fontSize:'1.5rem',flexShrink:0 }}>{icon}</span>
                <div>
                  <p style={{ fontWeight:600,color:'#e8f0fe',marginBottom:'0.25rem',fontFamily:"'Space Grotesk',sans-serif" }}>{title}</p>
                  <p style={{ color:'#8899bb',fontSize:'0.875rem',margin:0 }}>{text}</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Value cards */}
        <div style={{ display:'grid',gridTemplateColumns:'repeat(3,1fr)',gap:'1.5rem' }}>
          {values.map((v, i) => (
            <div key={v.title} className="about-fade fade-up l-card" style={{ padding:'2rem',transitionDelay:`${i*0.12}s` }}>
              <div className={`icon-box ${v.boxClass}`}>{v.icon}</div>
              <h3 style={{ fontFamily:"'Space Grotesk',sans-serif",fontSize:'1.1rem',fontWeight:700,color:v.color,marginBottom:'0.75rem' }}>{v.title}</h3>
              <p style={{ color:'#8899bb',fontSize:'0.9rem',lineHeight:1.7,margin:0 }}>{v.desc}</p>
            </div>
          ))}
        </div>
      </div>

      <style>{`
        @media(max-width:900px){
          #about .l-card[style*="grid-template-columns:1fr 1fr"]{grid-template-columns:1fr !important}
          #about div[style*="repeat(3,1fr)"]{grid-template-columns:1fr !important}
        }
        @media(max-width:600px){
          #about div[style*="repeat(3,1fr)"]{grid-template-columns:1fr !important}
        }
      `}</style>
    </section>
  )
}
