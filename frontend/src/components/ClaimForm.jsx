import React, { useState } from 'react'
import { submitClaim } from '../api/claims'
import LoadingSpinner from './LoadingSpinner'

export default function ClaimForm({ onClaimSubmitted }) {
  const [formData, setFormData] = useState({
    policy_number: 'POL-001',
    claimant_name: '',
    claimant_email: '',
    incident_type: 'comprehensive',
    incident_description: '',
    photo_files: []
  })

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const handleInputChange = (e) => {
    const { name, value } = e.target
    setFormData(prev => ({
      ...prev,
      [name]: value
    }))
  }

  const handlePhotoSelection = (e) => {
    const selectedFiles = Array.from(e.target.files || [])
    setFormData(prev => ({
      ...prev,
      photo_files: [...prev.photo_files, ...selectedFiles]
    }))
    e.target.value = ''
  }

  const handleRemovePhoto = (index) => {
    setFormData(prev => ({
      ...prev,
      photo_files: prev.photo_files.filter((_, i) => i !== index)
    }))
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError(null)
    setLoading(true)

    try {
      const result = await submitClaim(formData)
      onClaimSubmitted(result)
      
      // Reset form
      setFormData({
        policy_number: 'POL-001',
        claimant_name: '',
        claimant_email: '',
        incident_type: 'comprehensive',
        incident_description: '',
        photo_files: []
      })
    } catch (err) {
      setError(err.error || 'Failed to submit claim. Please try again.')
      console.error('Submission error:', err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="bg-white rounded-lg shadow p-6 space-y-4">
      <h2 className="text-2xl font-bold mb-6">Submit Insurance Claim</h2>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-800 px-4 py-3 rounded">
          {error}
        </div>
      )}

      <div>
        <label className="block text-sm font-medium mb-1">Policy Number</label>
        <input
          type="text"
          name="policy_number"
          value={formData.policy_number}
          onChange={handleInputChange}
          className="w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
          placeholder="e.g., POL-001"
          required
        />
        <p className="text-xs text-gray-500 mt-1">Test policies: POL-001 through POL-005</p>
      </div>

      <div>
        <label className="block text-sm font-medium mb-1">Claimant Name</label>
        <input
          type="text"
          name="claimant_name"
          value={formData.claimant_name}
          onChange={handleInputChange}
          className="w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
          placeholder="Your full name"
          required
        />
      </div>

      <div>
        <label className="block text-sm font-medium mb-1">Claimant Email</label>
        <input
          type="email"
          name="claimant_email"
          value={formData.claimant_email}
          onChange={handleInputChange}
          className="w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
          placeholder="you@example.com"
          required
        />
      </div>

      <div>
        <label className="block text-sm font-medium mb-1">Incident Type</label>
        <select
          name="incident_type"
          value={formData.incident_type}
          onChange={handleInputChange}
          className="w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
          required
        >
          <option value="comprehensive">Comprehensive</option>
          <option value="collision">Collision</option>
          <option value="third-party">Third-party</option>
          <option value="fire">Fire</option>
        </select>
        <p className="text-xs text-gray-500 mt-1">Match incident type to your test policy coverage when possible.</p>
      </div>

      <div>
        <label className="block text-sm font-medium mb-1">Incident Description</label>
        <textarea
          name="incident_description"
          value={formData.incident_description}
          onChange={handleInputChange}
          rows="4"
          className="w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
          placeholder="Describe what happened..."
          required
        />
      </div>

      <div>
        <label className="block text-sm font-medium mb-2">Damage Photos</label>
        <input
          type="file"
          accept="image/jpeg,image/png,image/webp"
          multiple
          onChange={handlePhotoSelection}
          className="w-full border border-gray-300 rounded px-3 py-2 bg-white"
        />
        <p className="text-xs text-gray-500 mt-1">Upload JPG, PNG, or WEBP photos from your device.</p>
        <div className="space-y-2">
          {formData.photo_files.map((file, index) => (
            <div key={index} className="flex items-center justify-between bg-gray-50 p-2 rounded">
              <span className="text-sm text-gray-600 truncate">{file.name}</span>
              <button
                type="button"
                onClick={() => handleRemovePhoto(index)}
                className="text-red-600 hover:text-red-800 text-sm font-medium"
              >
                Remove
              </button>
            </div>
          ))}
        </div>
      </div>

      <button
        type="submit"
        disabled={loading}
        className="w-full bg-blue-600 text-white py-2 rounded hover:bg-blue-700 disabled:bg-gray-400 font-medium transition"
      >
        {loading ? (
          <div className="flex items-center justify-center">
            <LoadingSpinner />
            <span className="ml-2">Submitting...</span>
          </div>
        ) : (
          'Submit Claim'
        )}
      </button>
    </form>
  )
}
