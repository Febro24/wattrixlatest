import { useState } from 'react'
import { authAPI } from '../../services/api'
import { useNavigate } from 'react-router-dom'

function DeleteAccountModal({ isOpen, onClose }) {
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState('')
    const navigate = useNavigate()

    const handleDelete = async () => {
        setLoading(true)
        setError('')
        try {
            await authAPI.deleteAccount()
            // Note: deleteAccount in api.js calls logout() on success
            navigate('/login')
        } catch (err) {
            setError(err.response?.data?.error || err.message || 'Failed to delete account')
            setLoading(false)
        }
    }

    if (!isOpen) return null

    return (
        <div className="fixed inset-0 bg-black/40 backdrop-blur-sm flex items-center justify-center z-50 transition-all p-4">
            <div className="glass-card max-w-md w-full border-none scale-in-center overflow-hidden">
                <div className="p-8">
                    <div className="flex items-center justify-center w-12 h-12 mx-auto bg-rose-500/10 rounded-full mb-4">
                        <svg
                            className="w-6 h-6 text-rose-500"
                            fill="none"
                            stroke="currentColor"
                            viewBox="0 0 24 24"
                            xmlns="http://www.w3.org/2000/svg"
                        >
                            <path
                                strokeLinecap="round"
                                strokeLinejoin="round"
                                strokeWidth="2.5"
                                d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
                            ></path>
                        </svg>
                    </div>
                    <h2 className="text-xl font-black text-center text-slate-900 dark:text-white uppercase tracking-tight">
                        Decommission Account?
                    </h2>
                    <div className="mt-4 text-[13px] text-center text-slate-500 dark:text-slate-400 space-y-4 font-medium leading-relaxed">
                        <p>
                            Are you sure you want to delete your node profile? This operation is <span className="font-black text-rose-500 underline decoration-rose-500/30 underline-offset-4">irreversible</span>.
                        </p>
                        <p className="text-[10px] text-slate-400 dark:text-slate-500 font-bold uppercase tracking-widest leading-loose">
                            Note: If you have existing energy transactions, your personal records will be anonymized to preserve network integrity.
                        </p>
                    </div>

                    {error && (
                        <div className="mt-6 bg-rose-500/10 border border-rose-500/20 text-rose-500 px-4 py-3 rounded-xl text-[10px] font-black uppercase tracking-tight text-center">
                            NODE_DELETION_ERROR: {error}
                        </div>
                    )}

                    <div className="mt-8 flex flex-col space-y-4">
                        <button
                            onClick={handleDelete}
                            disabled={loading}
                            className="w-full px-6 py-4 text-[10px] font-black uppercase tracking-widest text-white bg-rose-500 hover:bg-rose-600 rounded-xl transition-all shadow-lg shadow-rose-500/20 active:scale-[0.98] disabled:opacity-50 flex items-center justify-center"
                        >
                            {loading ? (
                                <>
                                    <svg className="animate-spin -ml-1 mr-3 h-4 w-4 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                                        <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                                        <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                                    </svg>
                                    Decommissioning...
                                </>
                            ) : 'Authorize Deletion'}
                        </button>
                        <button
                            onClick={onClose}
                            disabled={loading}
                            className="w-full px-6 py-4 text-[10px] font-black uppercase tracking-widest text-slate-500 dark:text-slate-400 glass hover:bg-black/5 dark:hover:bg-white/10 rounded-xl transition-all border border-black/10 dark:border-white/10"
                        >
                            Maintain Node Access
                        </button>
                    </div>
                </div>
            </div>
        </div>
    )
}

export default DeleteAccountModal
