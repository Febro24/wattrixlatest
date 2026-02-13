import { authAPI } from '../../services/api'
import { useNavigate } from 'react-router-dom'

function Header() {
  const navigate = useNavigate()

  const handleLogout = () => {
    authAPI.logout()
    navigate('/login')
  }

  return (
    <header className="bg-white shadow">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center py-4">
          <div className="flex items-center space-x-4">
            <h1 className="text-2xl font-bold text-primary-600">Wattrix</h1>
            <span className="text-sm text-gray-500">Energy Trading Platform</span>
            <nav className="ml-4 flex space-x-4">
              <button
                onClick={() => navigate('/')}
                className="text-sm font-medium text-gray-700 hover:text-gray-900 hover:underline"
              >
                Dashboard
              </button>
              <button
                onClick={() => navigate('/wallet')}
                className="text-sm font-medium text-gray-700 hover:text-gray-900 hover:underline"
              >
                Wallet
              </button>
            </nav>
          </div>
          <button
            onClick={handleLogout}
            className="px-4 py-2 text-sm font-medium text-gray-700 hover:text-gray-900 hover:bg-gray-100 rounded-md"
          >
            Logout
          </button>
        </div>
      </div>
    </header>
  )
}

export default Header

