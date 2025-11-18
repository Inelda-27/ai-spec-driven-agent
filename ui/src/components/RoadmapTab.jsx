function RoadmapTab({ roadmap, setRoadmap, onProcess, processing, results }) {
  const loadExample = () => {
    const example = `Feature: EV Charging Session Booking with Pre-Authorization

Actors:
- User (EV driver with mobile app)
- Mobile App (iOS/Android application)
- Charging Station (Physical charging point)
- Payment Gateway (Third-party payment processor)
- Station Management System (Backend system)

Workflow:
1. User opens mobile app and browses available charging stations
2. User selects a station and views details (power level, availability, pricing)
3. User initiates a charging session booking
4. System checks station availability in real-time
5. System calculates estimated cost based on power level and time-of-use pricing
6. System pre-authorizes payment for estimated amount + 20% buffer
7. User confirms and session is reserved for 15 minutes
8. User arrives at station and plugs in vehicle
9. User starts charging via app
10. Charging session runs, system monitors energy consumption
11. User stops charging OR session auto-stops when vehicle reaches 100% or timeout (2 hours max)
12. System calculates final amount based on actual energy consumed
13. System finalizes payment (charges actual amount, releases pre-auth remainder)
14. User receives receipt via email and in-app notification

Business Rules:
- Pre-authorization must be valid for at least 2 hours
- Payment must be idempotent
- Maximum session duration: 2 hours
- Reservation hold time: 15 minutes
- If payment gateway is down, session should still start but payment retried later

Constraints:
- All payment operations must be idempotent
- Payment gateway calls: 10 second timeout
- Station API calls: 5 second timeout
- Payment retry logic: 3 attempts with exponential backoff`
    setRoadmap(example)
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white mb-4">Upload Roadmap</h2>
        <p className="text-slate-400 mb-4">
          Paste or upload your roadmap document. The system will analyze it and generate a structured specification.
        </p>
        
        <div className="bg-slate-800 rounded-lg p-6">
          <div className="flex items-center justify-between mb-2">
            <label className="block text-sm font-medium text-slate-300">
              Roadmap Content
            </label>
            <button
              onClick={loadExample}
              className="text-xs px-3 py-1 bg-slate-700 hover:bg-slate-600 text-slate-300 rounded"
            >
              Load Example
            </button>
          </div>
          <textarea
            value={roadmap}
            onChange={(e) => setRoadmap(e.target.value)}
            placeholder="Paste your roadmap here...&#10;&#10;Example:&#10;Feature: User can book a charging session&#10;Actors: User, Charging Station, Payment Gateway&#10;Workflow: User selects station → Pre-authorizes payment → Starts session → Ends session → Finalizes payment"
            className="w-full h-64 px-4 py-3 bg-slate-900 border border-slate-700 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent"
          />
          
          <div className="mt-4 flex items-center justify-between">
            <div className="text-sm text-slate-400">
              {roadmap.length} characters
            </div>
            <button
              onClick={onProcess}
              disabled={processing || !roadmap.trim()}
              className="px-6 py-2 bg-purple-600 hover:bg-purple-700 disabled:bg-slate-700 disabled:cursor-not-allowed text-white rounded-lg font-medium"
            >
              {processing ? 'Processing...' : 'Process Roadmap'}
            </button>
          </div>
        </div>
      </div>

      {results?.ingestion && (
        <div className="bg-slate-800 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-white mb-4">Structured Roadmap</h3>
          <div className="bg-slate-900 rounded-lg p-4 overflow-x-auto">
            <pre className="text-sm text-slate-300 whitespace-pre-wrap">
              {JSON.stringify(results.ingestion.result, null, 2)}
            </pre>
          </div>
        </div>
      )}

      {results?.workflow_stages && (
        <div className="bg-slate-800 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-white mb-4">Workflow Progress</h3>
          <div className="flex flex-wrap gap-2">
            {results.workflow_stages.map((stage, idx) => (
              <span
                key={idx}
                className="px-3 py-1 bg-purple-600 text-white rounded-full text-sm"
              >
                {stage}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

export default RoadmapTab

