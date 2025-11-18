import React from 'react'
import {
  Download,
  Wand2,
  FileText,
  Scissors,
  Type,
  CheckCircle,
  XCircle,
  Loader2
} from 'lucide-react'

const statusConfig = {
  pending: {
    icon: Loader2,
    color: 'text-gray-400',
    bg: 'bg-gray-700'
  },
  downloading: {
    icon: Download,
    color: 'text-blue-400',
    bg: 'bg-blue-900'
  },
  transcribing: {
    icon: FileText,
    color: 'text-purple-400',
    bg: 'bg-purple-900'
  },
  analyzing: {
    icon: Wand2,
    color: 'text-yellow-400',
    bg: 'bg-yellow-900'
  },
  clipping: {
    icon: Scissors,
    color: 'text-tiktok-cyan',
    bg: 'bg-cyan-900'
  },
  captioning: {
    icon: Type,
    color: 'text-pink-400',
    bg: 'bg-pink-900'
  },
  completed: {
    icon: CheckCircle,
    color: 'text-green-400',
    bg: 'bg-green-900'
  },
  failed: {
    icon: XCircle,
    color: 'text-red-400',
    bg: 'bg-red-900'
  }
}

function ProcessingStatus({ job }) {
  const config = statusConfig[job.status] || statusConfig.pending
  const Icon = config.icon

  return (
    <div className="bg-gray-800 rounded-xl p-6">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold">Processing Status</h3>
        <span className={`px-3 py-1 rounded-full text-sm ${config.bg} ${config.color}`}>
          {job.status}
        </span>
      </div>

      {/* Progress Bar */}
      <div className="mb-4">
        <div className="flex justify-between text-sm text-gray-400 mb-2">
          <span>{job.message}</span>
          <span>{job.progress}%</span>
        </div>
        <div className="h-2 bg-gray-700 rounded-full overflow-hidden">
          <div
            className={`h-full rounded-full transition-all duration-500 ${
              job.status === 'completed'
                ? 'bg-green-500'
                : job.status === 'failed'
                ? 'bg-red-500'
                : 'bg-gradient-to-r from-tiktok-red to-tiktok-cyan progress-striped'
            }`}
            style={{ width: `${job.progress}%` }}
          />
        </div>
      </div>

      {/* Status Steps */}
      <div className="grid grid-cols-6 gap-2">
        {Object.entries(statusConfig).slice(1, 7).map(([status, cfg]) => {
          const StepIcon = cfg.icon
          const isActive = job.status === status
          const isPast = getStatusOrder(job.status) > getStatusOrder(status)

          return (
            <div
              key={status}
              className={`flex flex-col items-center p-2 rounded-lg transition ${
                isActive
                  ? cfg.bg
                  : isPast
                  ? 'bg-gray-700'
                  : 'bg-gray-900'
              }`}
            >
              <StepIcon
                className={`w-4 h-4 mb-1 ${
                  isActive
                    ? cfg.color
                    : isPast
                    ? 'text-green-400'
                    : 'text-gray-600'
                } ${isActive && status !== 'completed' && status !== 'failed' ? 'animate-pulse' : ''}`}
              />
              <span className="text-xs text-gray-400 capitalize hidden sm:block">
                {status.slice(0, 4)}
              </span>
            </div>
          )
        })}
      </div>

      {/* Error Message */}
      {job.error && (
        <div className="mt-4 p-3 bg-red-900/50 border border-red-700 rounded-lg">
          <p className="text-sm text-red-300">{job.error}</p>
        </div>
      )}

      {/* Job ID */}
      <div className="mt-4 text-xs text-gray-500">
        Job ID: {job.job_id}
      </div>
    </div>
  )
}

function getStatusOrder(status) {
  const order = [
    'pending',
    'downloading',
    'transcribing',
    'analyzing',
    'clipping',
    'captioning',
    'completed',
    'failed'
  ]
  return order.indexOf(status)
}

export default ProcessingStatus
