import React, { useState, useEffect } from 'react'
import axios from 'axios'
import VideoInput from './components/VideoInput'
import ProcessingStatus from './components/ProcessingStatus'
import ClipGallery from './components/ClipGallery'
import { Scissors, Zap, Video } from 'lucide-react'

function App() {
  const [jobs, setJobs] = useState([])
  const [activeJob, setActiveJob] = useState(null)
  const [loading, setLoading] = useState(false)

  // Poll for job updates
  useEffect(() => {
    const interval = setInterval(async () => {
      if (activeJob && !['completed', 'failed'].includes(activeJob.status)) {
        try {
          const response = await axios.get(`/api/jobs/${activeJob.job_id}`)
          setActiveJob(response.data)

          // Update jobs list
          setJobs(prev => prev.map(job =>
            job.job_id === response.data.job_id ? response.data : job
          ))
        } catch (error) {
          console.error('Error polling job:', error)
        }
      }
    }, 2000)

    return () => clearInterval(interval)
  }, [activeJob])

  const handleSubmit = async (url, options) => {
    setLoading(true)
    try {
      const response = await axios.post('/api/process', {
        video_url: url,
        ...options
      })

      const newJob = {
        ...response.data,
        clips: []
      }

      setJobs(prev => [newJob, ...prev])
      setActiveJob(newJob)
    } catch (error) {
      console.error('Error starting job:', error)
      alert('Failed to start processing: ' + (error.response?.data?.detail || error.message))
    } finally {
      setLoading(false)
    }
  }

  const handleBatchSubmit = async (urls, options) => {
    setLoading(true)
    try {
      const response = await axios.post('/api/batch', {
        urls: urls
      })

      const newJobs = response.data.map(job => ({
        ...job,
        clips: []
      }))

      setJobs(prev => [...newJobs, ...prev])
      if (newJobs.length > 0) {
        setActiveJob(newJobs[0])
      }
    } catch (error) {
      console.error('Error starting batch:', error)
      alert('Failed to start batch processing')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-gray-800 to-gray-900">
      {/* Header */}
      <header className="border-b border-gray-700 bg-gray-900/50 backdrop-blur">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="bg-gradient-to-r from-tiktok-red to-tiktok-cyan p-2 rounded-lg">
                <Scissors className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold">Content Repurposing Engine</h1>
                <p className="text-xs text-gray-400">YouTube to TikTok Clips</p>
              </div>
            </div>
            <div className="flex items-center space-x-2 text-sm text-gray-400">
              <Zap className="w-4 h-4 text-tiktok-cyan" />
              <span>{jobs.length} jobs processed</span>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Left Panel - Input */}
          <div className="lg:col-span-1">
            <VideoInput
              onSubmit={handleSubmit}
              onBatchSubmit={handleBatchSubmit}
              loading={loading}
            />
          </div>

          {/* Right Panel - Results */}
          <div className="lg:col-span-2 space-y-6">
            {/* Processing Status */}
            {activeJob && (
              <ProcessingStatus job={activeJob} />
            )}

            {/* Clips Gallery */}
            {activeJob && activeJob.clips && activeJob.clips.length > 0 && (
              <ClipGallery clips={activeJob.clips} jobId={activeJob.job_id} />
            )}

            {/* Empty State */}
            {!activeJob && (
              <div className="bg-gray-800 rounded-xl p-12 text-center">
                <Video className="w-16 h-16 text-gray-600 mx-auto mb-4" />
                <h3 className="text-lg font-medium text-gray-400 mb-2">
                  No clips yet
                </h3>
                <p className="text-sm text-gray-500">
                  Enter a YouTube URL to get started
                </p>
              </div>
            )}

            {/* Job History */}
            {jobs.length > 1 && (
              <div className="bg-gray-800 rounded-xl p-4">
                <h3 className="text-sm font-medium text-gray-400 mb-3">Recent Jobs</h3>
                <div className="space-y-2">
                  {jobs.slice(0, 5).map(job => (
                    <button
                      key={job.job_id}
                      onClick={() => setActiveJob(job)}
                      className={`w-full text-left p-3 rounded-lg transition ${
                        activeJob?.job_id === job.job_id
                          ? 'bg-gray-700'
                          : 'bg-gray-900 hover:bg-gray-700'
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <span className="text-sm truncate flex-1">
                          {job.job_id.slice(0, 8)}...
                        </span>
                        <span className={`text-xs px-2 py-1 rounded ${
                          job.status === 'completed'
                            ? 'bg-green-900 text-green-300'
                            : job.status === 'failed'
                            ? 'bg-red-900 text-red-300'
                            : 'bg-blue-900 text-blue-300'
                        }`}>
                          {job.status}
                        </span>
                      </div>
                    </button>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  )
}

export default App
