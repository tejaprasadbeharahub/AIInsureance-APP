import React, { useState } from 'react'
import ClaimForm from './components/ClaimForm'
import ClaimResult from './components/ClaimResult'
import ClaimsHistory from './components/ClaimsHistory'

export default function App() {
  const [currentTab, setCurrentTab] = useState('submit') // 'submit' or 'history'
  const [lastClaim, setLastClaim] = useState(null)

  const handleClaimSubmitted = (claim) => {
    setLastClaim(claim)
    setCurrentTab('result')
  }

  const handleClearResult = () => {
    setLastClaim(null)
    setCurrentTab('submit')
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-blue-100">
      {/* Header */}
      <header className="bg-blue-700 text-white shadow">
        <div className="max-w-6xl mx-auto px-4 py-6">
          <h1 className="text-3xl font-bold">🤖 Insurance Claims Adjuster</h1>
          <p className="text-blue-100 mt-1">AI-Powered Automated Claims Processing</p>
          <p className="text-blue-100 text-sm mt-1">Project 14 • AI-Forge 2026 Capstone</p>
        </div>
      </header>

      {/* Navigation */}
      <div className="bg-blue-600 sticky top-0 shadow">
        <div className="max-w-6xl mx-auto px-4">
          <div className="flex space-x-4">
            <button
              onClick={() => setCurrentTab('submit')}
              className={`py-3 px-4 font-medium transition ${
                currentTab === 'submit'
                  ? 'bg-white text-blue-700 border-b-2 border-white'
                  : 'text-white hover:bg-blue-500'
              }`}
            >
              Submit Claim
            </button>
            <button
              onClick={() => setCurrentTab('history')}
              className={`py-3 px-4 font-medium transition ${
                currentTab === 'history'
                  ? 'bg-white text-blue-700 border-b-2 border-white'
                  : 'text-white hover:bg-blue-500'
              }`}
            >
              Claims History
            </button>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <main className="max-w-6xl mx-auto px-4 py-8">
        {currentTab === 'submit' && (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2">
              <ClaimForm onClaimSubmitted={handleClaimSubmitted} />
            </div>
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
              <h3 className="font-semibold text-blue-900 mb-4">📋 Test Policies</h3>
              <div className="space-y-3 text-sm">
                <div>
                  <p className="font-medium text-blue-900">POL-001</p>
                  <p className="text-blue-700">Alice Johnson • Comprehensive</p>
                </div>
                <div>
                  <p className="font-medium text-blue-900">POL-002</p>
                  <p className="text-blue-700">Bob Martinez • Collision</p>
                </div>
                <div>
                  <p className="font-medium text-blue-900">POL-003</p>
                  <p className="text-blue-700">Carol Williams • Third-party</p>
                </div>
                <div>
                  <p className="font-medium text-blue-900">POL-004</p>
                  <p className="text-blue-700">David Lee • Expired ❌</p>
                </div>
                <div>
                  <p className="font-medium text-blue-900">POL-005</p>
                  <p className="text-blue-700">Emily Chen • Fire</p>
                </div>
              </div>
              <div className="mt-6 pt-6 border-t border-blue-200">
                <h3 className="font-semibold text-blue-900 mb-2">💡 Tips</h3>
                <ul className="text-sm text-blue-700 space-y-1">
                  <li>• Try POL-004 to trigger a denied decision</li>
                  <li>• Submit same policy 3× for fraud flags</li>
                  <li>• Add photo URLs to trigger damage assessment</li>
                </ul>
              </div>
            </div>
          </div>
        )}

        {currentTab === 'history' && (
          <ClaimsHistory />
        )}

        {currentTab === 'result' && lastClaim && (
          <div className="space-y-4">
            <button
              onClick={handleClearResult}
              className="text-blue-600 hover:text-blue-800 font-medium"
            >
              ← Submit Another Claim
            </button>
            <ClaimResult claim={lastClaim} />
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="bg-gray-800 text-gray-400 py-6 mt-12">
        <div className="max-w-6xl mx-auto px-4 text-center text-sm">
          <p>AI-Forge 2026 Capstone • Automated Insurance Claims Adjuster</p>
          <p className="mt-1">Backend: FastAPI + LangGraph | Frontend: React + Vite + Tailwind</p>
        </div>
      </footer>
    </div>
  )
}
