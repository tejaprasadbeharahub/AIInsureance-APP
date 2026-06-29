import React, { useEffect, useState } from 'react'
import { getClaimsHistory, getClaimDetail } from '../api/claims'
import LoadingSpinner from './LoadingSpinner'
import ClaimResult from './ClaimResult'

export default function ClaimsHistory() {
  const [claims, setClaims] = useState([])
  const [selectedClaim, setSelectedClaim] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    loadClaimsHistory()
  }, [])

  const loadClaimsHistory = async () => {
    try {
      setLoading(true)
      setError(null)
      const data = await getClaimsHistory(50, 0)
      setClaims(data.claims || [])
    } catch (err) {
      setError('Failed to load claims history')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const handleClaimClick = async (claim) => {
    try {
      const detail = await getClaimDetail(claim.claim_id)
      setSelectedClaim(detail)
    } catch (err) {
      console.error('Error loading claim detail:', err)
    }
  }

  if (selectedClaim) {
    return (
      <div className="space-y-4">
        <button
          onClick={() => setSelectedClaim(null)}
          className="text-blue-600 hover:text-blue-800 font-medium"
        >
          ← Back to History
        </button>
        <ClaimResult claim={selectedClaim} />
      </div>
    )
  }

  if (loading) {
    return (
      <div className="flex justify-center items-center py-12">
        <LoadingSpinner />
        <span className="ml-2 text-gray-600">Loading claims history...</span>
      </div>
    )
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 text-red-800 px-4 py-3 rounded">
        {error}
      </div>
    )
  }

  if (claims.length === 0) {
    return (
      <div className="bg-gray-50 border border-gray-300 rounded p-8 text-center text-gray-600">
        <p className="text-lg">No claims submitted yet</p>
        <p className="text-sm mt-2">Submit a claim to see it appear here</p>
      </div>
    )
  }

  const getDecisionColor = (decision) => {
    switch (decision) {
      case 'approved':
        return 'text-green-600 bg-green-50'
      case 'denied':
        return 'text-red-600 bg-red-50'
      case 'escalated':
        return 'text-yellow-600 bg-yellow-50'
      default:
        return 'text-gray-600 bg-gray-50'
    }
  }

  return (
    <div className="bg-white rounded-lg shadow overflow-hidden">
      <div className="px-6 py-4 bg-gray-50 border-b border-gray-200">
        <h2 className="text-xl font-bold">Claims History</h2>
        <p className="text-sm text-gray-600 mt-1">Total claims: {claims.length}</p>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full">
          <thead className="bg-gray-100 border-b border-gray-200">
            <tr>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-700">Policy</th>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-700">Claimant</th>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-700">Incident</th>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-700">Decision</th>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-700">Payout</th>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-700">Date</th>
            </tr>
          </thead>
          <tbody>
            {claims.map((claim, idx) => (
              <tr
                key={idx}
                onClick={() => handleClaimClick(claim)}
                className="border-b border-gray-200 hover:bg-gray-50 cursor-pointer transition"
              >
                <td className="px-6 py-4 text-sm font-medium">{claim.policy_number}</td>
                <td className="px-6 py-4 text-sm">{claim.claimant_name}</td>
                <td className="px-6 py-4 text-sm capitalize">{claim.incident_type}</td>
                <td className="px-6 py-4 text-sm">
                  <span className={`px-3 py-1 rounded-full text-xs font-semibold ${getDecisionColor(claim.decision)}`}>
                    {claim.decision?.toUpperCase()}
                  </span>
                </td>
                <td className="px-6 py-4 text-sm font-medium">
                  {claim.payout_amount ? `$${claim.payout_amount.toLocaleString()}` : '-'}
                </td>
                <td className="px-6 py-4 text-sm text-gray-600">
                  {claim.created_at ? new Date(claim.created_at).toLocaleDateString() : '-'}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
