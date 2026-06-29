/**
 * API client for insurance claims adjuster frontend.
 * Handles all HTTP communication with the backend.
 */

import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_BASE_URL?.trim() || '/api'

// Create axios instance with default config
const apiClient = axios.create({
  baseURL: API_BASE,
})

/**
 * Submit a new insurance claim for adjudication.
 * @param {Object} claim - Claim submission data
 * @returns {Promise} Adjudication result
 */
export const submitClaim = async (claim) => {
  try {
    const hasFiles = Array.isArray(claim.photo_files) && claim.photo_files.length > 0

    if (hasFiles) {
      const formData = new FormData()
      formData.append('policy_number', claim.policy_number)
      formData.append('claimant_name', claim.claimant_name)
      formData.append('claimant_email', claim.claimant_email)
      formData.append('incident_type', claim.incident_type)
      formData.append('incident_description', claim.incident_description)

      claim.photo_files.forEach((file) => {
        formData.append('photos', file)
      })

      const response = await apiClient.post('/claims', formData)
      return response.data
    }

    const response = await apiClient.post('/claims', {
      policy_number: claim.policy_number,
      claimant_name: claim.claimant_name,
      claimant_email: claim.claimant_email,
      incident_type: claim.incident_type,
      incident_description: claim.incident_description,
      photo_urls: [],
    })
    return response.data
  } catch (error) {
    console.error('Error submitting claim:', error)
    throw error.response?.data || { error: 'Failed to submit claim' }
  }
}

/**
 * Get claims history with pagination.
 * @param {number} limit - Number of claims to retrieve
 * @param {number} offset - Pagination offset
 * @returns {Promise} List of claims
 */
export const getClaimsHistory = async (limit = 50, offset = 0) => {
  try {
    const response = await apiClient.get('/claims', { params: { limit, offset } })
    return response.data
  } catch (error) {
    console.error('Error fetching claims history:', error)
    throw error.response?.data || { error: 'Failed to fetch claims history' }
  }
}

/**
 * Get detailed information about a specific claim.
 * @param {string} claimId - Claim ID
 * @returns {Promise} Claim details
 */
export const getClaimDetail = async (claimId) => {
  try {
    const response = await apiClient.get(`/claims/${claimId}`)
    return response.data
  } catch (error) {
    console.error('Error fetching claim detail:', error)
    throw error.response?.data || { error: 'Failed to fetch claim detail' }
  }
}
