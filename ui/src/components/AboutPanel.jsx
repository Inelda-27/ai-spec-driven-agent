import PropTypes from 'prop-types'

const Section = ({ title, items }) => (
  <div className="bg-slate-800/60 border border-slate-700 rounded-lg p-4">
    <h4 className="text-sm font-semibold text-slate-200 tracking-wide uppercase mb-3">
      {title}
    </h4>
    <div className="space-y-3">
      {items.map((item) => (
        <div
          key={item.name}
          className="rounded-lg bg-slate-900/50 border border-slate-700 p-3"
        >
          <div className="flex items-center justify-between">
            <p className="text-sm font-medium text-white">{item.name}</p>
            <span className="text-xs text-purple-300 bg-purple-900/40 border border-purple-500/40 rounded-full px-2 py-0.5">
              {item.category}
            </span>
          </div>
          <p className="text-sm text-slate-300 mt-1">{item.description}</p>
        </div>
      ))}
    </div>
  </div>
)

Section.propTypes = {
  title: PropTypes.string.isRequired,
  items: PropTypes.arrayOf(
    PropTypes.shape({
      name: PropTypes.string.isRequired,
      description: PropTypes.string.isRequired,
      category: PropTypes.string.isRequired
    })
  )
}

const AboutPanel = ({
  data,
  loading,
  error,
  onClose,
  onRetry,
  openJson
}) => {
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/80 backdrop-blur-sm px-4">
      <div className="w-full max-w-5xl bg-slate-900 border border-slate-700 rounded-2xl shadow-2xl overflow-hidden">
        <div className="flex items-center justify-between border-b border-slate-800 bg-slate-900/70 px-6 py-4">
          <div>
            <p className="text-xs uppercase tracking-wider text-slate-400">
              About SpecAgent Studio
            </p>
            <h3 className="text-xl font-semibold text-white">
              {data?.service || 'SpecAgent Studio'}
            </h3>
          </div>
          <div className="flex items-center gap-3">
            <button
              onClick={openJson}
              className="text-sm border border-slate-700 bg-slate-800 text-slate-200 px-3 py-1.5 rounded-lg hover:bg-slate-750 transition"
            >
              View JSON
            </button>
            <button
              onClick={onClose}
              className="text-sm border border-slate-700 text-slate-400 px-3 py-1.5 rounded-lg hover:bg-slate-800 transition"
            >
              Close
            </button>
          </div>
        </div>

        <div className="max-h-[80vh] overflow-y-auto px-6 py-5 space-y-6">
          {loading && (
            <div className="flex items-center justify-center py-20 text-slate-300">
              <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-purple-500 mr-3" />
              Loading tech stack...
            </div>
          )}

          {error && (
            <div className="bg-red-900/40 border border-red-700 text-red-200 px-4 py-3 rounded-lg flex items-center justify-between">
              <p>{error}</p>
              <button
                onClick={onRetry}
                className="text-sm border border-red-500/40 px-3 py-1 rounded-lg hover:bg-red-500/10 transition"
              >
                Retry
              </button>
            </div>
          )}

          {!loading && !error && data && (
            <>
              <div className="grid gap-4 bg-slate-800/40 border border-slate-700 rounded-xl p-4">
                <div className="flex flex-wrap items-center gap-4">
                  <span className="text-xs tracking-wider uppercase text-slate-400">
                    Version {data.version}
                  </span>
                  <span className="text-xs tracking-wider uppercase text-purple-300">
                    {data.architecture?.pattern}
                  </span>
                </div>
                <p className="text-slate-200 text-sm leading-relaxed">
                  {data.description}
                </p>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <Section title="Backend" items={data.tech_stack?.backend || []} />
                <Section title="Frontend" items={data.tech_stack?.frontend || []} />
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <Section
                  title="Infrastructure"
                  items={data.tech_stack?.infrastructure || []}
                />
                <Section title="AI & ML" items={data.tech_stack?.ai_ml || []} />
              </div>

              <div className="bg-slate-800/60 border border-slate-700 rounded-lg p-4">
                <h4 className="text-sm font-semibold text-slate-200 tracking-wide uppercase mb-3">
                  Agents
                </h4>
                <div className="grid gap-3 md:grid-cols-2">
                  {data.architecture?.agents?.map((agent) => (
                    <div
                      key={agent.name}
                      className="flex items-center justify-between bg-slate-900/40 border border-slate-800 rounded-lg px-3 py-2"
                    >
                      <div>
                        <p className="text-white text-sm font-semibold">
                          {agent.name}
                        </p>
                        <p className="text-xs text-slate-400">{agent.role}</p>
                      </div>
                      <span
                        className={`text-xs font-medium px-2 py-0.5 rounded-full ${
                          agent.required
                            ? 'bg-green-500/20 text-green-300 border border-green-500/40'
                            : 'bg-slate-700 text-slate-300 border border-slate-600'
                        }`}
                      >
                        {agent.required ? 'Required' : 'Optional'}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  )
}

AboutPanel.propTypes = {
  data: PropTypes.object,
  loading: PropTypes.bool,
  error: PropTypes.string,
  onClose: PropTypes.func.isRequired,
  onRetry: PropTypes.func.isRequired,
  openJson: PropTypes.func.isRequired
}

export default AboutPanel

