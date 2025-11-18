function TestsTab({ tests }) {
  const testData = tests?.result || {}
  const scenarios = testData.test_scenarios || []
  const apiTests = testData.api_contract_tests || []
  const unitTests = testData.unit_test_outlines || []
  const integrationTests = testData.integration_test_scenarios || []
  const summary = testData.summary || {}

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white mb-4">Test Cases & Contracts</h2>
        <p className="text-slate-400 mb-6">
          Comprehensive test scenarios generated from the specification.
        </p>

        {summary.total_scenarios > 0 && (
          <div className="bg-slate-800 rounded-lg p-4 mb-6">
            <div className="grid grid-cols-4 gap-4">
              <div>
                <div className="text-2xl font-bold text-purple-400">{summary.total_scenarios}</div>
                <div className="text-sm text-slate-400">Total Scenarios</div>
              </div>
              <div>
                <div className="text-2xl font-bold text-blue-400">{summary.api_tests_count || 0}</div>
                <div className="text-sm text-slate-400">API Tests</div>
              </div>
              <div>
                <div className="text-2xl font-bold text-green-400">{unitTests.length}</div>
                <div className="text-sm text-slate-400">Unit Test Components</div>
              </div>
              <div>
                <div className="text-2xl font-bold text-yellow-400">{integrationTests.length}</div>
                <div className="text-sm text-slate-400">Integration Scenarios</div>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Test Scenarios */}
      {scenarios.length > 0 && (
        <div className="bg-slate-800 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-white mb-4">Test Scenarios (Given/When/Then)</h3>
          <div className="space-y-4">
            {scenarios.map((scenario, idx) => (
              <div key={scenario.id || idx} className="bg-slate-900 rounded-lg p-4">
                <div className="flex items-start justify-between mb-3">
                  <div className="flex items-center space-x-2">
                    <span className="px-2 py-1 bg-purple-600 text-white text-xs rounded">
                      {scenario.id || `TC${idx + 1}`}
                    </span>
                    {scenario.type && (
                      <span className="px-2 py-1 bg-slate-700 text-slate-300 text-xs rounded">
                        {scenario.type}
                      </span>
                    )}
                    {scenario.priority && (
                      <span className={`px-2 py-1 text-xs rounded ${
                        scenario.priority === 'high' ? 'bg-red-600 text-white' :
                        scenario.priority === 'medium' ? 'bg-yellow-600 text-white' :
                        'bg-green-600 text-white'
                      }`}>
                        {scenario.priority}
                      </span>
                    )}
                  </div>
                </div>
                
                <h4 className="font-medium text-white mb-3">{scenario.name}</h4>
                
                <div className="space-y-2 text-sm">
                  <div>
                    <span className="text-green-400 font-medium">Given:</span>
                    <span className="text-slate-300 ml-2">{scenario.given}</span>
                  </div>
                  <div>
                    <span className="text-blue-400 font-medium">When:</span>
                    <span className="text-slate-300 ml-2">{scenario.when}</span>
                  </div>
                  <div>
                    <span className="text-purple-400 font-medium">Then:</span>
                    <span className="text-slate-300 ml-2">{scenario.then}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* API Contract Tests */}
      {apiTests.length > 0 && (
        <div className="bg-slate-800 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-white mb-4">API Contract Tests</h3>
          <div className="space-y-4">
            {apiTests.map((apiTest, idx) => (
              <div key={idx} className="bg-slate-900 rounded-lg p-4">
                <div className="flex items-center space-x-2 mb-3">
                  <span className="px-2 py-1 bg-blue-600 text-white text-xs rounded">
                    {apiTest.method}
                  </span>
                  <span className="font-mono text-purple-400">{apiTest.endpoint}</span>
                </div>
                {apiTest.test_cases && apiTest.test_cases.length > 0 && (
                  <div className="mt-3 space-y-3">
                    {apiTest.test_cases.map((testCase, tIdx) => (
                      <div key={tIdx} className="bg-slate-800 rounded p-3">
                        <h5 className="font-medium text-white mb-2">{testCase.name}</h5>
                        <p className="text-slate-400 text-sm mb-2">{testCase.scenario}</p>
                        <div className="grid grid-cols-2 gap-4 text-xs">
                          <div>
                            <span className="text-slate-400">Request:</span>
                            <pre className="text-slate-300 mt-1 whitespace-pre-wrap">
                              {JSON.stringify(testCase.request, null, 2)}
                            </pre>
                          </div>
                          <div>
                            <span className="text-slate-400">Expected Response:</span>
                            <pre className="text-slate-300 mt-1 whitespace-pre-wrap">
                              {JSON.stringify(testCase.expected_response, null, 2)}
                            </pre>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Unit Test Outlines */}
      {unitTests.length > 0 && (
        <div className="bg-slate-800 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-white mb-4">Unit Test Outlines</h3>
          <div className="space-y-4">
            {unitTests.map((unitTest, idx) => (
              <div key={idx} className="bg-slate-900 rounded-lg p-4">
                <h4 className="font-medium text-white mb-3">{unitTest.component}</h4>
                {unitTest.test_methods && unitTest.test_methods.length > 0 && (
                  <div className="space-y-2">
                    {unitTest.test_methods.map((method, mIdx) => (
                      <div key={mIdx} className="bg-slate-800 rounded p-3">
                        <div className="font-mono text-purple-400 mb-1">{method.name}</div>
                        <p className="text-slate-300 text-sm mb-2">{method.description}</p>
                        {method.assertions && method.assertions.length > 0 && (
                          <div>
                            <span className="text-xs text-slate-400">Assertions:</span>
                            <ul className="list-disc list-inside text-sm text-slate-300 mt-1">
                              {method.assertions.map((assertion, aIdx) => (
                                <li key={aIdx}>{assertion}</li>
                              ))}
                            </ul>
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Integration Test Scenarios */}
      {integrationTests.length > 0 && (
        <div className="bg-slate-800 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-white mb-4">Integration Test Scenarios</h3>
          <div className="space-y-4">
            {integrationTests.map((integrationTest, idx) => (
              <div key={idx} className="bg-slate-900 rounded-lg p-4">
                <h4 className="font-medium text-white mb-2">{integrationTest.name}</h4>
                <p className="text-slate-300 text-sm mb-3">{integrationTest.description}</p>
                {integrationTest.systems_involved && integrationTest.systems_involved.length > 0 && (
                  <div className="mb-3">
                    <span className="text-xs text-slate-400">Systems:</span>
                    <div className="flex flex-wrap gap-2 mt-1">
                      {integrationTest.systems_involved.map((system, sIdx) => (
                        <span key={sIdx} className="px-2 py-1 bg-blue-600 text-white text-xs rounded">
                          {system}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
                {integrationTest.steps && integrationTest.steps.length > 0 && (
                  <div className="mb-3">
                    <span className="text-xs text-slate-400">Steps:</span>
                    <ol className="list-decimal list-inside text-sm text-slate-300 mt-1">
                      {integrationTest.steps.map((step, stepIdx) => (
                        <li key={stepIdx}>{step}</li>
                      ))}
                    </ol>
                  </div>
                )}
                <div className="mt-3">
                  <span className="text-xs text-slate-400">Expected Outcome:</span>
                  <p className="text-slate-300 text-sm mt-1">{integrationTest.expected_outcome}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Full Test Data JSON */}
      <div className="bg-slate-800 rounded-lg p-6">
        <h3 className="text-lg font-semibold text-white mb-4">Full Test Data (JSON)</h3>
        <div className="bg-slate-900 rounded-lg p-4 overflow-x-auto">
          <pre className="text-xs text-slate-300 whitespace-pre-wrap">
            {JSON.stringify(testData, null, 2)}
          </pre>
        </div>
      </div>
    </div>
  )
}

export default TestsTab

