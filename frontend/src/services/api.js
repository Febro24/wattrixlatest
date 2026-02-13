/**
 * API service for backend communication
 */
import axios from 'axios'
import API_BASE_URL, { API_ENDPOINTS } from '../config/api'

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('auth_token')
    if (token) {
      config.headers.Authorization = `Token ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Handle unauthorized - clear token and redirect to login
      localStorage.removeItem('auth_token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

/**
 * Authentication API
 */
export const authAPI = {
  login: async (username, password) => {
    const response = await api.post(API_ENDPOINTS.AUTH_TOKEN, {
      username,
      password,
    })
    if (response.data.token) {
      localStorage.setItem('auth_token', response.data.token)
    }
    return response.data
  },

  signup: async (username, email, password, houseAddress) => {
    const response = await api.post(API_ENDPOINTS.AUTH_SIGNUP, {
      username,
      email,
      password,
      house_address: houseAddress,
    })
    if (response.data.token) {
      localStorage.setItem('auth_token', response.data.token)
    }
    return response.data
  },

  logout: () => {
    localStorage.removeItem('auth_token')
  },

  isAuthenticated: () => {
    return !!localStorage.getItem('auth_token')
  },
}

/**
 * Prosumer API
 */
export const prosumerAPI = {
  getAll: async () => {
    const response = await api.get(API_ENDPOINTS.PROSUMERS)
    return response.data
  },

  getCurrent: async () => {
    const response = await api.get(API_ENDPOINTS.PROSUMER_CURRENT)
    return response.data
  },

  getById: async (id) => {
    const response = await api.get(`${API_ENDPOINTS.PROSUMERS}${id}/`)
    return response.data
  },

  getStats: async (id) => {
    const response = await api.get(API_ENDPOINTS.PROSUMER_STATS(id))
    return response.data
  },

  getForecast: async (id, hours = 24) => {
    const response = await api.get(API_ENDPOINTS.PROSUMER_FORECAST(id), {
      params: { hours },
    })
    return response.data
  },
}

/**
 * Energy Data API
 */
export const energyDataAPI = {
  getAll: async (params = {}) => {
    const response = await api.get(API_ENDPOINTS.ENERGY_DATA, { params })
    return response.data
  },

  create: async (data) => {
    const response = await api.post(API_ENDPOINTS.ENERGY_DATA, data)
    return response.data
  },

  getSummary: async (params = {}) => {
    const response = await api.get(API_ENDPOINTS.ENERGY_DATA_SUMMARY, { params })
    return response.data
  },
}

/**
 * Listings API
 */
export const listingsAPI = {
  getAll: async (params = {}) => {
    const response = await api.get(API_ENDPOINTS.LISTINGS, { params })
    return response.data
  },

  create: async (data) => {
    const response = await api.post(API_ENDPOINTS.LISTINGS, data)
    return response.data
  },

  getById: async (id) => {
    const response = await api.get(`${API_ENDPOINTS.LISTINGS}${id}/`)
    return response.data
  },

  cancel: async (id) => {
    const response = await api.delete(`${API_ENDPOINTS.LISTINGS}${id}/`)
    return response.data
  },
}

/**
 * Transactions API
 */
export const transactionsAPI = {
  getAll: async (params = {}) => {
    const response = await api.get(API_ENDPOINTS.TRANSACTIONS, { params })
    return response.data
  },

  getById: async (id) => {
    const response = await api.get(`${API_ENDPOINTS.TRANSACTIONS}${id}/`)
    return response.data
  },
}

/**
 * Energy Request API
 */
export const energyRequestAPI = {
  request: async (buyerId, requiredUnits, maxPricePerKwh) => {
    const response = await api.post(API_ENDPOINTS.ENERGY_REQUEST, {
      buyer_id: buyerId,
      required_units: requiredUnits,
      max_price_per_kwh: maxPricePerKwh,
    })
    return response.data
  },

  getEligibleSellers: async (requiredUnits, maxPricePerKwh, excludeProsumerId = null) => {
    const params = {
      required_units: requiredUnits,
      max_price_per_kwh: maxPricePerKwh,
    }
    if (excludeProsumerId) {
      params.exclude_prosumer_id = excludeProsumerId
    }
    const response = await api.get(API_ENDPOINTS.ENERGY_REQUEST, { params })
    return response.data
  },
}

/**
 * Blockchain API
 */
export const blockchainAPI = {
  getStatus: async () => {
    const response = await api.get(API_ENDPOINTS.BLOCKCHAIN_STATUS)
    return response.data
  },

  getProsumerId: async () => {
    const response = await api.get(API_ENDPOINTS.BLOCKCHAIN_PROSUMER_ID)
    return response.data
  },
}

/**
 * Wallet API
 */
export const walletAPI = {
  getWallet: async () => {
    const response = await api.get(API_ENDPOINTS.WALLET)
    return response.data
  },

  getTransactions: async () => {
    const response = await api.get(API_ENDPOINTS.WALLET_TRANSACTIONS)
    return response.data
  },

  topup: async (amount, paymentMethod = 'SIMULATED') => {
    const response = await api.post(API_ENDPOINTS.WALLET_TOPUP, {
      amount,
      payment_method: paymentMethod,
    })
    return response.data
  },
}

/**
 * Trade API
 */
export const tradeAPI = {
  getInvoice: async (tradeId) => {
    const response = await api.get(API_ENDPOINTS.TRADE_INVOICE(tradeId))
    return response.data
  },
}

export default api

