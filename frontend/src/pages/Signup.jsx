import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { authAPI } from '../services/api'
import ThemeToggle from '../components/layout/ThemeToggle'
import logoImg from '../assets/wattrix-logo.png'

function Signup() {
  const [username, setUsername] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [houseAddress, setHouseAddress] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')

    // Verify password and confirm password match
    if (password !== confirmPassword) {
      setError('Password and Confirm password do not match')
      return
    }

    setLoading(true)

    try {
      await authAPI.signup(username, email, password, houseAddress)
      navigate('/dashboard')
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to create account')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-transparent text-slate-900 dark:text-slate-200 selection:bg-primary-500/30 relative overflow-hidden py-10 transition-colors duration-300">
      <div className="absolute top-8 right-8 z-50">
        <ThemeToggle />
      </div>

      {/* Background Glows */}
      <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] bg-primary-500/20 dark:bg-primary-500/10 blur-[120px] rounded-full"></div>
      <div className="absolute bottom-[-10%] right-[-10%] w-[40%] h-[40%] bg-indigo-500/20 dark:bg-indigo-500/10 blur-[120px] rounded-full"></div>

      <div className="max-w-lg w-full p-10 glass-card border-none relative z-10 scale-in-center">
        <div className="text-center mb-10 flex flex-col items-center">
          <img src={logoImg} alt="WATTRIX Logo" className="h-16 w-auto drop-shadow-md mb-4 hover:scale-105 transition-transform" style={{ filter: 'drop-shadow(0 0 12px rgba(0,212,255,0.4))' }} />
          <h1 className="text-4xl font-black bg-gradient-to-r from-slate-900 via-slate-700 to-slate-900 dark:from-white dark:via-gray-400 dark:to-white bg-clip-text text-transparent tracking-tighter mb-2" style={{ fontFamily: "'Orbitron', sans-serif" }}>
            WATTRIX
          </h1>
          <p className="text-slate-500 dark:text-slate-500 text-xs font-bold uppercase tracking-widest">
            Protocol Node Initialization
          </p>
        </div>

        <form className="space-y-6" onSubmit={handleSubmit}>
          {error && (
            <div className="bg-rose-500/10 border border-rose-500/20 text-rose-400 px-4 py-3 rounded-xl text-xs font-bold uppercase tracking-tight">
              INITIALIZATION_ERROR: {error}
            </div>
          )}

          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            <div>
              <label htmlFor="username" className="block text-[10px] font-black text-slate-500 uppercase tracking-widest mb-2 px-1">
                Node Name
              </label>
              <input
                id="username"
                type="text"
                required
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                placeholder="alpha_node"
                className="w-full bg-black/5 dark:bg-white/5 border border-black/10 dark:border-white/10 rounded-xl px-4 py-3 text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary-500 focus:bg-black/10 dark:focus:bg-white/[0.08] transition-all placeholder:text-slate-400 dark:placeholder:text-slate-700 text-sm font-medium"
              />
            </div>
            <div>
              <label htmlFor="email" className="block text-[10px] font-black text-slate-500 uppercase tracking-widest mb-2 px-1">
                Communications
              </label>
              <input
                id="email"
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="admin@wattrix.io"
                className="w-full bg-black/5 dark:bg-white/5 border border-black/10 dark:border-white/10 rounded-xl px-4 py-3 text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary-500 focus:bg-black/10 dark:focus:bg-white/[0.08] transition-all placeholder:text-slate-400 dark:placeholder:text-slate-700 text-sm font-medium"
              />
            </div>
            <div>
              <label htmlFor="password" className="block text-[10px] font-black text-slate-500 uppercase tracking-widest mb-2 px-1">
                Security Key
              </label>
              <input
                id="password"
                type="password"
                required
                minLength={6}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                className="w-full bg-black/5 dark:bg-white/5 border border-black/10 dark:border-white/10 rounded-xl px-4 py-3 text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary-500 focus:bg-black/10 dark:focus:bg-white/[0.08] transition-all placeholder:text-slate-400 dark:placeholder:text-slate-700 text-sm font-medium"
              />
            </div>
            <div>
              <label htmlFor="confirmPassword" className="block text-[10px] font-black text-slate-500 uppercase tracking-widest mb-2 px-1">
                Verify Key
              </label>
              <input
                id="confirmPassword"
                type="password"
                required
                minLength={6}
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                placeholder="••••••••"
                className="w-full bg-black/5 dark:bg-white/5 border border-black/10 dark:border-white/10 rounded-xl px-4 py-3 text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary-500 focus:bg-black/10 dark:focus:bg-white/[0.08] transition-all placeholder:text-slate-400 dark:placeholder:text-slate-700 text-sm font-medium"
              />
            </div>
            <div className="md:col-span-2">
              <label htmlFor="houseAddress" className="block text-[10px] font-black text-slate-500 uppercase tracking-widest mb-2 px-1">
                Physical Grid Location
              </label>
              <input
                id="houseAddress"
                type="text"
                required
                value={houseAddress}
                onChange={(e) => setHouseAddress(e.target.value)}
                placeholder="Sector 7G, Industrial District"
                className="w-full bg-black/5 dark:bg-white/5 border border-black/10 dark:border-white/10 rounded-xl px-4 py-3 text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary-500 focus:bg-black/10 dark:focus:bg-white/[0.08] transition-all placeholder:text-slate-400 dark:placeholder:text-slate-700 text-sm font-medium"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full btn-primary py-4 text-xs font-black uppercase tracking-[0.2em] shadow-primary-500/10 mt-4"
          >
            {loading ? 'Initializing Node...' : 'Authorize Deployment'}
          </button>

          <div className="text-center mt-8">
            <Link
              to="/login"
              className="text-[10px] font-black text-slate-500 hover:text-primary-400 uppercase tracking-widest transition-colors border-b border-transparent hover:border-primary-400 pb-1"
            >
              Already Registered? Access Terminal
            </Link>
          </div>
        </form>
      </div>

      <div className="mt-12 text-[10px] font-black text-slate-600 uppercase tracking-[0.3em] opacity-40">
        Secured by Wattrix Cryptographic Layer
      </div>
    </div>
  )
}

export default Signup
