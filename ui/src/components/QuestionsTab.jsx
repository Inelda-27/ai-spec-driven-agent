function QuestionsTab({ questions, qaAnswers, onAnswerChange, onContinue, processing }) {
  const questionsList = questions?.result?.questions || []
  const summary = questions?.result?.summary || {}

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white mb-4">Clarifying Questions</h2>
        <p className="text-slate-400 mb-4">
          Please answer these questions to help generate a more precise specification.
        </p>

        {summary.total_questions > 0 && (
          <div className="bg-slate-800 rounded-lg p-4 mb-6">
            <div className="grid grid-cols-3 gap-4">
              <div>
                <div className="text-2xl font-bold text-purple-400">{summary.total_questions}</div>
                <div className="text-sm text-slate-400">Total Questions</div>
              </div>
              <div>
                <div className="text-2xl font-bold text-yellow-400">{summary.high_priority_count || 0}</div>
                <div className="text-sm text-slate-400">High Priority</div>
              </div>
              <div>
                <div className="text-2xl font-bold text-blue-400">{Object.keys(summary.by_category || {}).length}</div>
                <div className="text-sm text-slate-400">Categories</div>
              </div>
            </div>
          </div>
        )}

        <div className="space-y-4">
          {questionsList.map((question, idx) => (
            <div key={question.id || idx} className="bg-slate-800 rounded-lg p-6">
              <div className="flex items-start justify-between mb-3">
                <div className="flex items-center space-x-2">
                  <span className="px-2 py-1 bg-purple-600 text-white text-xs rounded">
                    {question.id || `Q${idx + 1}`}
                  </span>
                  {question.category && (
                    <span className="px-2 py-1 bg-slate-700 text-slate-300 text-xs rounded">
                      {question.category}
                    </span>
                  )}
                  {question.priority && (
                    <span className={`px-2 py-1 text-xs rounded ${
                      question.priority === 'high' ? 'bg-red-600 text-white' :
                      question.priority === 'medium' ? 'bg-yellow-600 text-white' :
                      'bg-green-600 text-white'
                    }`}>
                      {question.priority}
                    </span>
                  )}
                </div>
              </div>
              
              <h3 className="text-lg font-semibold text-white mb-2">
                {question.question}
              </h3>
              
              {question.context && (
                <p className="text-slate-400 text-sm mb-4">{question.context}</p>
              )}
              
              <textarea
                value={qaAnswers[question.id] || ''}
                onChange={(e) => onAnswerChange(question.id, e.target.value)}
                placeholder="Enter your answer here..."
                className="w-full h-24 px-4 py-3 bg-slate-900 border border-slate-700 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent"
              />
            </div>
          ))}
        </div>

        <div className="flex justify-end mt-6">
          <button
            onClick={onContinue}
            disabled={processing || questionsList.length === 0}
            className="px-6 py-2 bg-purple-600 hover:bg-purple-700 disabled:bg-slate-700 disabled:cursor-not-allowed text-white rounded-lg font-medium"
          >
            {processing ? 'Generating Specification...' : 'Continue to Specification'}
          </button>
        </div>
      </div>
    </div>
  )
}

export default QuestionsTab

