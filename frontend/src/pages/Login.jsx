import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { authAPI } from '../services/api'
import ThemeToggle from '../components/layout/ThemeToggle'
import logoImg from '../assets/wattrix-logo.png'

function Login() {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [metaMaskLoading, setMetaMaskLoading] = useState(false)
  const navigate = useNavigate()

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    try {
      await authAPI.login(username, password)
      navigate('/dashboard')
    } catch (err) {
      setError(err.response?.data?.non_field_errors?.[0] || err.response?.data?.error || 'Invalid credentials')
    } finally {
      setLoading(false)
    }
  }

  const handleMetaMaskLogin = async () => {
    setError('')
    setMetaMaskLoading(true)
    try {
      await authAPI.loginWithMetaMask()
      navigate('/dashboard')
    } catch (err) {
      setError(err.response?.data?.error || err.message || 'MetaMask login failed')
    } finally {
      setMetaMaskLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-transparent text-slate-900 dark:text-slate-200 selection:bg-primary-500/30 relative overflow-hidden transition-colors duration-300">
      <div className="absolute top-8 right-8 z-50">
        <ThemeToggle />
      </div>

      {/* Background Glows */}
      <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] bg-primary-500/20 dark:bg-primary-500/10 blur-[120px] rounded-full"></div>
      <div className="absolute bottom-[-10%] right-[-10%] w-[40%] h-[40%] bg-indigo-500/20 dark:bg-indigo-500/10 blur-[120px] rounded-full"></div>

      <div className="max-w-md w-full p-10 glass-card border-none relative z-10 scale-in-center">
        <div className="text-center mb-10 flex flex-col items-center">
          <img src={logoImg} alt="WATTRIX Logo" className="h-16 w-auto drop-shadow-md mb-4 hover:scale-105 transition-transform" style={{ filter: 'drop-shadow(0 0 12px rgba(0,212,255,0.4))' }} />
          <h1 className="text-4xl font-black bg-gradient-to-r from-slate-900 via-slate-700 to-slate-900 dark:from-white dark:via-gray-400 dark:to-white bg-clip-text text-transparent tracking-tighter mb-2" style={{ fontFamily: "'Orbitron', sans-serif" }}>
            WATTRIX
          </h1>
          <p className="text-slate-500 dark:text-slate-500 text-sm font-bold uppercase tracking-widest">
            Identity Authorization
          </p>
        </div>

        <form className="space-y-6" onSubmit={handleSubmit}>
          {error && (
            <div className="bg-rose-500/10 border border-rose-500/20 text-rose-400 px-4 py-3 rounded-xl text-xs font-bold animate-shake uppercase tracking-tight">
              ERROR: {error}
            </div>
          )}

          <div className="space-y-5">
            <div>
              <label htmlFor="username" className="block text-[10px] font-black text-slate-500 uppercase tracking-widest mb-2 px-1">
                Operator ID
              </label>
              <input
                id="username"
                type="text"
                required
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                placeholder="root_admin"
                className="w-full bg-black/5 dark:bg-white/5 border border-black/10 dark:border-white/10 rounded-xl px-4 py-3 text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary-500 focus:bg-black/10 dark:focus:bg-white/[0.08] transition-all placeholder:text-slate-400 dark:placeholder:text-slate-700 text-sm font-medium"
              />
            </div>
            <div>
              <label htmlFor="password" className="block text-[10px] font-black text-slate-500 uppercase tracking-widest mb-2 px-1">
                Access Token
              </label>
              <input
                id="password"
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                className="w-full bg-black/5 dark:bg-white/5 border border-black/10 dark:border-white/10 rounded-xl px-4 py-3 text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary-500 focus:bg-black/10 dark:focus:bg-white/[0.08] transition-all placeholder:text-slate-400 dark:placeholder:text-slate-700 text-sm font-medium"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full btn-primary py-4 text-xs font-black uppercase tracking-[0.2em] shadow-primary-500/10"
          >
            {loading ? 'Decrypting Access...' : 'Connect to Network'}
          </button>

          <div className="relative my-8">
            <div className="absolute inset-0 flex items-center">
              <div className="w-full border-t border-white/5" />
            </div>
            <div className="relative flex justify-center text-[10px] uppercase font-black tracking-widest">
              <span className="px-4 bg-white dark:bg-[#020617] backdrop-blur-sm text-slate-500 dark:text-slate-600 transition-colors">Cross-Chain Auth</span>
            </div>
          </div>

          <button
            type="button"
            onClick={handleMetaMaskLogin}
            disabled={metaMaskLoading}
            className="w-full flex justify-center items-center gap-3 py-4 glass text-slate-900 dark:text-white hover:bg-black/5 dark:hover:bg-white/10 rounded-xl transition-all border border-black/10 dark:border-white/10 group active:scale-95 disabled:opacity-50"
          >
            <span className="text-xl group-hover:scale-125 transition-transform">🦊</span>
            <span className="text-xs font-black uppercase tracking-widest">{metaMaskLoading ? 'Connecting...' : 'MetaMask Bridge'}</span>
          </button>

          <div className="text-center mt-8">
            <Link
              to="/signup"
              className="text-[10px] font-black text-slate-500 hover:text-primary-400 uppercase tracking-widest transition-colors border-b border-transparent hover:border-primary-400 pb-1"
            >
              Request Node Deployment? Register here
            </Link>
          </div>
        </form>
      </div>

      <div className="mt-12 text-[10px] font-black text-slate-600 uppercase tracking-[0.3em] opacity-40">
        Wattrix Core v2.4.0-STABLE // Secure Terminal
      </div>
    </div>
  )

}

export default Login

