import { useTheme } from '../../context/ThemeContext'

function ThemeToggle() {
    const { theme, toggleTheme } = useTheme()

    return (
        <button
            onClick={toggleTheme}
            className="p-2.5 rounded-xl glass hover:bg-white/10 dark:hover:bg-white/5 transition-all duration-300 group relative overflow-hidden"
            aria-label="Toggle Theme"
            title={theme === 'dark' ? 'Switch to Light Mode' : 'Switch to Dark Mode'}
        >
            <div className="relative w-5 h-5 flex items-center justify-center">
                {/* Sun Icon */}
                <span
                    className={`absolute inset-0 flex items-center justify-center transform transition-all duration-500 ${theme === 'dark' ? 'translate-y-10 opacity-0' : 'translate-y-0 opacity-100 rotate-0'
                        }`}
                >
                    ☀️
                </span>

                {/* Moon Icon */}
                <span
                    className={`absolute inset-0 flex items-center justify-center transform transition-all duration-500 ${theme === 'dark' ? 'translate-y-0 opacity-100 rotate-0' : '-translate-y-10 opacity-0'
                        }`}
                >
                    🌙
                </span>
            </div>

            {/* Subtle background glow depending on theme */}
            <div className={`absolute inset-0 opacity-0 group-hover:opacity-20 transition-opacity duration-300 pointer-events-none ${theme === 'dark' ? 'bg-blue-400' : 'bg-amber-400'
                }`}></div>
        </button>
    )
}

export default ThemeToggle
