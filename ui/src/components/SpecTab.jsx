function SpecTab({ spec }) {
  const specData = spec?.result || {}
  const mermaidDiagrams = specData.mermaid_diagrams || {}

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white mb-4">Specification</h2>
        <p className="text-slate-400 mb-6">
          Detailed specification generated from your roadmap and answers.
        </p>
      </div>

      {/* Feature Overview */}
      {specData.feature_name && (
        <div className="bg-slate-800 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-white mb-4">Feature: {specData.feature_name}</h3>
          {specData.domain_model && (
            <div className="mt-4">
              <h4 className="text-md font-medium text-slate-300 mb-2">Domain Model</h4>
              <div className="bg-slate-900 rounded-lg p-4">
                <pre className="text-sm text-slate-300 whitespace-pre-wrap">
                  {JSON.stringify(specData.domain_model, null, 2)}
                </pre>
              </div>
            </div>
          )}
        </div>
      )}

      {/* States */}
      {specData.states && specData.states.length > 0 && (
        <div className="bg-slate-800 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-white mb-4">States</h3>
          <div className="space-y-3">
            {specData.states.map((state, idx) => (
              <div key={idx} className="bg-slate-900 rounded-lg p-4">
                <h4 className="font-medium text-purple-400 mb-2">{state.name}</h4>
                <p className="text-slate-300 text-sm mb-2">{state.description}</p>
                {state.invariants && state.invariants.length > 0 && (
                  <div className="mt-2">
                    <span className="text-xs text-slate-400">Invariants:</span>
                    <ul className="list-disc list-inside text-sm text-slate-300 mt-1">
                      {state.invariants.map((inv, i) => (
                        <li key={i}>{inv}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Transitions */}
      {specData.transitions && specData.transitions.length > 0 && (
        <div className="bg-slate-800 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-white mb-4">State Transitions</h3>
          <div className="space-y-3">
            {specData.transitions.map((transition, idx) => (
              <div key={idx} className="bg-slate-900 rounded-lg p-4">
                <div className="flex items-center space-x-2 mb-2">
                  <span className="font-medium text-blue-400">{transition.from}</span>
                  <span className="text-slate-500">→</span>
                  <span className="font-medium text-green-400">{transition.to}</span>
                  <span className="text-slate-500">via</span>
                  <span className="font-medium text-purple-400">{transition.trigger}</span>
                </div>
                {transition.preconditions && transition.preconditions.length > 0 && (
                  <div className="mt-2">
                    <span className="text-xs text-slate-400">Preconditions:</span>
                    <ul className="list-disc list-inside text-sm text-slate-300 mt-1">
                      {transition.preconditions.map((pre, i) => (
                        <li key={i}>{pre}</li>
                      ))}
                    </ul>
                  </div>
                )}
                {transition.postconditions && transition.postconditions.length > 0 && (
                  <div className="mt-2">
                    <span className="text-xs text-slate-400">Postconditions:</span>
                    <ul className="list-disc list-inside text-sm text-slate-300 mt-1">
                      {transition.postconditions.map((post, i) => (
                        <li key={i}>{post}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Invariants */}
      {specData.invariants && specData.invariants.length > 0 && (
        <div className="bg-slate-800 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-white mb-4">Global Invariants</h3>
          <div className="bg-slate-900 rounded-lg p-4">
            <ul className="list-disc list-inside text-slate-300 space-y-1">
              {specData.invariants.map((invariant, idx) => (
                <li key={idx}>{invariant}</li>
              ))}
            </ul>
          </div>
        </div>
      )}

      {/* Mermaid Diagrams */}
      {Object.keys(mermaidDiagrams).length > 0 && (
        <div className="bg-slate-800 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-white mb-4">Diagrams</h3>
          <div className="space-y-4">
            {mermaidDiagrams.state_diagram && (
              <div>
                <h4 className="text-md font-medium text-slate-300 mb-2">State Diagram</h4>
                <div className="bg-slate-900 rounded-lg p-4">
                  <pre className="text-sm text-slate-300 whitespace-pre-wrap font-mono">
                    {mermaidDiagrams.state_diagram}
                  </pre>
                </div>
              </div>
            )}
            {mermaidDiagrams.sequence_diagram && (
              <div>
                <h4 className="text-md font-medium text-slate-300 mb-2">Sequence Diagram</h4>
                <div className="bg-slate-900 rounded-lg p-4">
                  <pre className="text-sm text-slate-300 whitespace-pre-wrap font-mono">
                    {mermaidDiagrams.sequence_diagram}
                  </pre>
                </div>
              </div>
            )}
            {mermaidDiagrams.flow_diagram && (
              <div>
                <h4 className="text-md font-medium text-slate-300 mb-2">Flow Diagram</h4>
                <div className="bg-slate-900 rounded-lg p-4">
                  <pre className="text-sm text-slate-300 whitespace-pre-wrap font-mono">
                    {mermaidDiagrams.flow_diagram}
                  </pre>
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* API Contracts */}
      {specData.api_contracts && specData.api_contracts.length > 0 && (
        <div className="bg-slate-800 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-white mb-4">API Contracts</h3>
          <div className="space-y-4">
            {specData.api_contracts.map((contract, idx) => (
              <div key={idx} className="bg-slate-900 rounded-lg p-4">
                <div className="flex items-center space-x-2 mb-2">
                  <span className="px-2 py-1 bg-blue-600 text-white text-xs rounded">
                    {contract.method}
                  </span>
                  <span className="font-mono text-purple-400">{contract.endpoint}</span>
                </div>
                <div className="mt-2">
                  <pre className="text-sm text-slate-300 whitespace-pre-wrap">
                    {JSON.stringify(contract, null, 2)}
                  </pre>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Full Spec JSON */}
      <div className="bg-slate-800 rounded-lg p-6">
        <h3 className="text-lg font-semibold text-white mb-4">Full Specification (JSON)</h3>
        <div className="bg-slate-900 rounded-lg p-4 overflow-x-auto">
          <pre className="text-xs text-slate-300 whitespace-pre-wrap">
            {JSON.stringify(specData, null, 2)}
          </pre>
        </div>
      </div>
    </div>
  )
}

export default SpecTab

