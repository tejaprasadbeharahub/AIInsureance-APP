import React from 'react'

const decisionColors = {
  approved: { bg: 'bg-green-50', border: 'border-green-200', text: 'text-green-800', badge: 'bg-green-100 text-green-800' },
  denied: { bg: 'bg-red-50', border: 'border-red-200', text: 'text-red-800', badge: 'bg-red-100 text-red-800' },
  escalated: { bg: 'bg-yellow-50', border: 'border-yellow-200', text: 'text-yellow-800', badge: 'bg-yellow-100 text-yellow-800' }
}

export default function ClaimResult({ claim }) {
  if (!claim) return null

  const colors = decisionColors[claim.decision] || decisionColors.escalated
  const decisionIcons = {
    approved: '✓',
    denied: '✗',
    escalated: '!'
  }

  return (
    <div className={`rounded-lg border-2 ${colors.border} ${colors.bg} p-6 space-y-6`}>
      <div>
        <h2 className="text-2xl font-bold mb-4">Claim Adjudication Result</h2>

        {/* Decision Badge */}
        <div className="flex items-center space-x-4 mb-6">
          <div className={`w-16 h-16 rounded-full ${colors.badge} flex items-center justify-center text-3xl font-bold`}>
            {decisionIcons[claim.decision]}
          </div>
          <div>
            <p className={`text-lg font-bold ${colors.text} uppercase`}>
              {claim.decision}
            </p>
            <p className="text-sm text-gray-600">{claim.decision_reason}</p>
          </div>
        </div>
      </div>

      {/* Claim Summary */}
      <div className="grid grid-cols-2 gap-4">
        <div>
          <p className="text-sm text-gray-600">Policy Number</p>
          <p className="font-semibold">{claim.policy_number}</p>
        </div>
        <div>
          <p className="text-sm text-gray-600">Claimant</p>
          <p className="font-semibold">{claim.claimant_name}</p>
        </div>
        <div>
          <p className="text-sm text-gray-600">Email</p>
          <p className="font-semibold">{claim.claimant_email || '-'}</p>
        </div>
        <div>
          <p className="text-sm text-gray-600">Incident Type</p>
          <p className="font-semibold capitalize">{claim.incident_type}</p>
        </div>
        <div>
          <p className="text-sm text-gray-600">Claim ID</p>
          <p className="font-semibold text-xs">{claim.claim_id}</p>
        </div>
      </div>

      {/* Policy Verification */}
      {claim.policy_valid !== null && (
        <div className="bg-white rounded p-4 border border-gray-200">
          <h3 className="font-semibold mb-2">Policy Verification</h3>
          <div className="grid grid-cols-2 gap-2 text-sm">
            <div>
              <p className="text-gray-600">Status</p>
              <p className={claim.policy_valid ? 'text-green-600 font-semibold' : 'text-red-600 font-semibold'}>
                {claim.policy_valid ? 'Valid' : 'Invalid'}
              </p>
            </div>
            {claim.policy_holder_name && (
              <div>
                <p className="text-gray-600">Holder Name</p>
                <p className="font-semibold">{claim.policy_holder_name}</p>
              </div>
            )}
            {claim.coverage_type && (
              <div>
                <p className="text-gray-600">Coverage Type</p>
                <p className="font-semibold capitalize">{claim.coverage_type}</p>
              </div>
            )}
            {claim.coverage_limit && (
              <div>
                <p className="text-gray-600">Coverage Limit</p>
                <p className="font-semibold">${claim.coverage_limit.toLocaleString()}</p>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Damage Assessment */}
      {claim.damage_description && (
        <div className="bg-white rounded p-4 border border-gray-200">
          <h3 className="font-semibold mb-2">Damage Assessment</h3>
          <div className="space-y-2 text-sm">
            <div>
              <p className="text-gray-600">Description</p>
              <p>{claim.damage_description}</p>
            </div>
            {claim.estimated_repair_cost !== null && (
              <div>
                <p className="text-gray-600">Estimated Repair Cost</p>
                <p className="text-lg font-bold text-blue-600">${claim.estimated_repair_cost.toLocaleString()}</p>
              </div>
            )}
            {claim.damage_severity && (
              <div>
                <p className="text-gray-600">Severity</p>
                <p className="font-semibold capitalize">{claim.damage_severity}</p>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Fraud Detection */}
      {claim.fraud_risk && (
        <div className="bg-white rounded p-4 border border-gray-200">
          <h3 className="font-semibold mb-2">Fraud Detection</h3>
          <div className="space-y-2 text-sm">
            <div>
              <p className="text-gray-600">Fraud Risk</p>
              <p className={`font-semibold capitalize ${
                claim.fraud_risk === 'high' ? 'text-red-600' :
                claim.fraud_risk === 'medium' ? 'text-yellow-600' :
                'text-green-600'
              }`}>
                {claim.fraud_risk}
              </p>
            </div>
            {claim.fraud_flags && claim.fraud_flags.length > 0 && (
              <div>
                <p className="text-gray-600">Red Flags</p>
                <ul className="list-disc list-inside">
                  {claim.fraud_flags.map((flag, i) => (
                    <li key={i} className="text-gray-700">{flag}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Payout */}
      {claim.decision === 'approved' && claim.payout_amount !== null && (
        <div className="bg-green-100 rounded p-4 border border-green-300">
          <p className="text-sm text-gray-600">Approved Payout Amount</p>
          <p className="text-3xl font-bold text-green-700">${claim.payout_amount.toLocaleString()}</p>
        </div>
      )}

      {/* Email Draft */}
      {claim.email_draft && (
        <div>
          <h3 className="font-semibold mb-2">Generated Customer Email</h3>
          {claim.email_sent !== null && claim.email_sent !== undefined && (
            <p className={`text-sm mb-2 ${claim.email_sent ? 'text-green-700' : 'text-amber-700'}`}>
              {claim.email_sent ? 'Email sent successfully.' : 'Email not sent (SMTP not configured or send failed).'}
            </p>
          )}
          <div className="bg-white border border-gray-300 rounded p-4 whitespace-pre-wrap text-sm text-gray-700">
            {claim.email_draft}
          </div>
        </div>
      )}

      {/* Error Message */}
      {claim.error && (
        <div className="bg-red-50 border border-red-200 text-red-800 px-4 py-3 rounded">
          <p className="text-sm font-semibold">Error</p>
          <p className="text-sm">{claim.error}</p>
        </div>
      )}
    </div>
  )
}
