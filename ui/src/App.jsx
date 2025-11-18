import { useState } from 'react'
import axios from 'axios'
import RoadmapTab from './components/RoadmapTab'
import QuestionsTab from './components/QuestionsTab'
import SpecTab from './components/SpecTab'
import TestsTab from './components/TestsTab'
import AboutPanel from './components/AboutPanel'

const API_BASE = import.meta.env.API_URL || 'http://localhost:8002'

function App() {
  const [activeTab, setActiveTab] = useState('roadmap')
  const [roadmap, setRoadmap] = useState('')
  const [processing, setProcessing] = useState(false)
  const [results, setResults] = useState(null)
  const [qaAnswers, setQaAnswers] = useState({})
  const [error, setError] = useState(null)
  const [aboutOpen, setAboutOpen] = useState(false)
  const [aboutData, setAboutData] = useState(null)
  const [aboutLoading, setAboutLoading] = useState(false)
  const [aboutError, setAboutError] = useState(null)
  const fetchAbout = async () => {
    try {
      setAboutError(null)
      setAboutLoading(true)
      const response = await axios.get(`${API_BASE}/about`)
      setAboutData(response.data)
    } catch (err) {
      setAboutError(err.response?.data?.detail || err.message || 'Failed to load about data')
    } finally {
      setAboutLoading(false)
    }
  }

  const handleOpenAbout = () => {
    setAboutOpen(true)
    if (!aboutData && !aboutLoading) {
      fetchAbout()
    }
  }

  const handleCloseAbout = () => {
    setAboutOpen(false)
  }

  const handleOpenJson = () => {
    window.open(`${API_BASE}/about`, '_blank', 'noopener')
  }


  const handleProcessRoadmap = async () => {
    if (!roadmap.trim()) {
      setError('Please enter a roadmap')
      return
    }

    setProcessing(true)
    setError(null)

    try {
      const response = await axios.post(`${API_BASE}/api/v1/process-roadmap`, {
        roadmap: roadmap,
        model: 'gpt-4o',
        enable_domain_policy: false,
        enable_formal_model: false,
        enable_review: false,
        stop_at_stage: 'questions' // Stop after questions to allow user to answer
      })

      setResults(response.data)
      
      // If we have questions, switch to questions tab
      if (response.data.questions) {
        setActiveTab('questions')
      } else if (response.data.spec) {
        setActiveTab('spec')
      }
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'Failed to process roadmap')
      console.error('Error processing roadmap:', err)
    } finally {
      setProcessing(false)
    }
  }

  const handleAnswerQuestions = async () => {
    if (!results || !results.questions) {
      setError('No questions to answer')
      return
    }

    // Convert qaAnswers object to array format
    const answers = Object.entries(qaAnswers).map(([questionId, answer]) => ({
      question_id: questionId,
      answer: answer,
      category: results.questions.result?.questions?.find(q => q.id === questionId)?.category
    })).filter(a => a.answer.trim())

    if (answers.length === 0) {
      setError('Please answer at least one question')
      return
    }

    setProcessing(true)
    setError(null)

    try {
      const response = await axios.post(`${API_BASE}/api/v1/continue-workflow`, {
        previous_results: results,
        qa_answers: answers
      })

      setResults(response.data)
      setActiveTab('spec')
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'Failed to continue workflow')
      console.error('Error continuing workflow:', err)
    } finally {
      setProcessing(false)
    }
  }

  const handleAnswerChange = (questionId, answer) => {
    setQaAnswers(prev => ({
      ...prev,
      [questionId]: answer
    }))
  }

  return (
    <div className="min-h-screen bg-slate-900">
      {/* Header */}
      <header className="bg-slate-800 border-b border-slate-700">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center">
              <h1 className="text-2xl font-bold text-white">SpecAgent Studio</h1>
              <span className="ml-3 px-2 py-1 text-xs bg-purple-500 text-white rounded">Multi-Agent System</span>
            </div>
            <div className="flex items-center space-x-4">
              <button
                onClick={handleOpenAbout}
                className="border border-slate-700 text-slate-200 px-3 py-1.5 rounded-lg text-sm hover:bg-slate-800 transition"
              >
                About
              </button>
              {processing && (
                <div className="flex items-center text-slate-400">
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-purple-500 mr-2"></div>
                  Processing...
                </div>
              )}
            </div>
          </div>
        </div>
      </header>

      {/* Navigation Tabs */}
      <nav className="bg-slate-800 border-b border-slate-700">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex space-x-8">
            {[
              { id: 'roadmap', label: 'Roadmap' },
              { id: 'questions', label: 'Questions', disabled: !results?.questions },
              { id: 'spec', label: 'Specification', disabled: !results?.spec },
              { id: 'tests', label: 'Tests', disabled: !results?.tests }
            ].map(tab => (
              <button
                key={tab.id}
                onClick={() => !tab.disabled && setActiveTab(tab.id)}
                disabled={tab.disabled}
                className={`py-4 px-1 border-b-2 font-medium text-sm ${
                  activeTab === tab.id
                    ? 'border-purple-500 text-purple-400'
                    : tab.disabled
                    ? 'border-transparent text-slate-600 cursor-not-allowed'
                    : 'border-transparent text-slate-400 hover:text-slate-300 hover:border-slate-300'
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>
        </div>
      </nav>

      {/* Error Message */}
      {error && (
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-4">
          <div className="bg-red-900/50 border border-red-700 text-red-200 px-4 py-3 rounded">
            <strong>Error:</strong> {error}
          </div>
        </div>
      )}

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {activeTab === 'roadmap' && (
          <RoadmapTab
            roadmap={roadmap}
            setRoadmap={setRoadmap}
            onProcess={handleProcessRoadmap}
            processing={processing}
            results={results}
          />
        )}
        {activeTab === 'questions' && results?.questions && (
          <QuestionsTab
            questions={results.questions}
            qaAnswers={qaAnswers}
            onAnswerChange={handleAnswerChange}
            onContinue={handleAnswerQuestions}
            processing={processing}
          />
        )}
        {activeTab === 'spec' && results?.spec && (
          <SpecTab spec={results.spec} />
        )}
        {activeTab === 'tests' && results?.tests && (
          <TestsTab tests={results.tests} />
        )}
      </main>

      {aboutOpen && (
        <AboutPanel
          data={aboutData}
          loading={aboutLoading}
          error={aboutError}
          onClose={handleCloseAbout}
          onRetry={fetchAbout}
          openJson={handleOpenJson}
        />
      )}
    </div>
  )
}

export default App

