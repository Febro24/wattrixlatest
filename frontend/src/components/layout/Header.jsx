import { useState } from 'react'
import { authAPI } from '../../services/api'
import { useNavigate } from 'react-router-dom'
import DeleteAccountModal from './DeleteAccountModal'
import ThemeToggle from './ThemeToggle'

import logoImg from '../../assets/wattrix-logo.png'

function Header() {
  const navigate = useNavigate()
  const [showDeleteModal, setShowDeleteModal] = useState(false)

  const handleLogout = () => {
    authAPI.logout()
    navigate('/login')
  }

  return (
    <header className="sticky top-0 z-50 glass border-b border-black/5 dark:border-white/5 shadow-xl transition-colors duration-300">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center py-4">
          <div className="flex items-center space-x-6">
            <div className="flex items-center space-x-2 group cursor-pointer" onClick={() => navigate('/')}>
              <img src={logoImg} alt="WATTRIX Logo" className="h-8 w-auto drop-shadow-md transition-transform group-hover:scale-110" style={{ filter: 'drop-shadow(0 0 6px rgba(0,212,255,0.4))' }} />
              <h1 className="text-2xl font-bold bg-gradient-to-r from-slate-900 via-slate-700 to-slate-900 dark:from-white dark:via-gray-400 dark:to-white bg-clip-text text-transparent group-hover:from-primary-400 group-hover:to-primary-600 transition-all" style={{ fontFamily: "'Orbitron', sans-serif" }}>
                WATTRIX
              </h1>
            </div>
            <nav className="hidden md:flex items-center space-x-1">
              <button
                onClick={() => navigate('/dashboard')}
                className="px-4 py-2 text-sm font-medium text-slate-600 dark:text-gray-300 hover:text-primary-500 dark:hover:text-white hover:bg-black/5 dark:hover:bg-white/5 rounded-lg transition-all"
              >
                Dashboard
              </button>
              <button
                onClick={() => navigate('/wallet')}
                className="px-4 py-2 text-sm font-medium text-slate-600 dark:text-gray-300 hover:text-primary-500 dark:hover:text-white hover:bg-black/5 dark:hover:bg-white/5 rounded-lg transition-all"
              >
                Wallet
              </button>
            </nav>
          </div>
          <div className="flex items-center space-x-3">
            <ThemeToggle />
            <div className="h-6 w-px bg-black/10 dark:bg-white/10 mx-1"></div>
            <button
              onClick={() => setShowDeleteModal(true)}
              className="px-4 py-2 text-sm font-medium text-red-500 hover:text-red-400 hover:bg-red-500/10 rounded-lg transition-all"
              title="Delete Account"
            >
              Delete Account
            </button>
            <button
              onClick={handleLogout}
              className="px-4 py-2 text-sm font-medium text-slate-600 dark:text-gray-300 hover:text-red-500 dark:hover:text-white hover:bg-black/5 dark:hover:bg-white/5 rounded-lg border border-black/5 dark:border-white/10 transition-all"
            >
              Logout
            </button>
          </div>
        </div>
      </div>

      <DeleteAccountModal
        isOpen={showDeleteModal}
        onClose={() => setShowDeleteModal(false)}
      />
    </header>
  )
}

export default Header


