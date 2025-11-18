import React, { useState } from 'react'
import { Link, Settings, Plus, Trash2, Loader2 } from 'lucide-react'

function VideoInput({ onSubmit, onBatchSubmit, loading }) {
  const [url, setUrl] = useState('')
  const [batchUrls, setBatchUrls] = useState([''])
  const [mode, setMode] = useState('single') // 'single' or 'batch'
  const [showOptions, setShowOptions] = useState(false)
  const [options, setOptions] = useState({
    max_clips: 5,
    min_duration: 15,
    max_duration: 60,
    caption_style: 'bold',
    auto_crop: true
  })

  const handleSubmit = (e) => {
    e.preventDefault()
    if (mode === 'single' && url) {
      onSubmit(url, options)
    } else if (mode === 'batch') {
      const validUrls = batchUrls.filter(u => u.trim())
      if (validUrls.length > 0) {
        onBatchSubmit(validUrls, options)
      }
    }
  }

  const addBatchUrl = () => {
    setBatchUrls([...batchUrls, ''])
  }

  const removeBatchUrl = (index) => {
    setBatchUrls(batchUrls.filter((_, i) => i !== index))
  }

  const updateBatchUrl = (index, value) => {
    const newUrls = [...batchUrls]
    newUrls[index] = value
    setBatchUrls(newUrls)
  }

  return (
    <div className="bg-gray-800 rounded-xl p-6">
      <h2 className="text-lg font-semibold mb-4">Process Video</h2>

      {/* Mode Toggle */}
      <div className="flex bg-gray-900 rounded-lg p-1 mb-4">
        <button
          onClick={() => setMode('single')}
          className={`flex-1 py-2 px-4 rounded-md text-sm transition ${
            mode === 'single'
              ? 'bg-tiktok-red text-white'
              : 'text-gray-400 hover:text-white'
          }`}
        >
          Single Video
        </button>
        <button
          onClick={() => setMode('batch')}
          className={`flex-1 py-2 px-4 rounded-md text-sm transition ${
            mode === 'batch'
              ? 'bg-tiktok-red text-white'
              : 'text-gray-400 hover:text-white'
          }`}
        >
          Batch Process
        </button>
      </div>

      <form onSubmit={handleSubmit} className="space-y-4">
        {/* Single URL Input */}
        {mode === 'single' && (
          <div>
            <label className="block text-sm text-gray-400 mb-2">
              YouTube URL
            </label>
            <div className="relative">
              <Link className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-500" />
              <input
                type="url"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                placeholder="https://youtube.com/watch?v=..."
                className="w-full bg-gray-900 border border-gray-700 rounded-lg py-3 pl-10 pr-4 text-sm focus:outline-none focus:border-tiktok-cyan"
                required
              />
            </div>
          </div>
        )}

        {/* Batch URLs Input */}
        {mode === 'batch' && (
          <div>
            <label className="block text-sm text-gray-400 mb-2">
              YouTube URLs
            </label>
            <div className="space-y-2">
              {batchUrls.map((batchUrl, index) => (
                <div key={index} className="flex gap-2">
                  <div className="relative flex-1">
                    <Link className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-500" />
                    <input
                      type="url"
                      value={batchUrl}
                      onChange={(e) => updateBatchUrl(index, e.target.value)}
                      placeholder="https://youtube.com/watch?v=..."
                      className="w-full bg-gray-900 border border-gray-700 rounded-lg py-3 pl-10 pr-4 text-sm focus:outline-none focus:border-tiktok-cyan"
                    />
                  </div>
                  {batchUrls.length > 1 && (
                    <button
                      type="button"
                      onClick={() => removeBatchUrl(index)}
                      className="p-3 bg-gray-900 border border-gray-700 rounded-lg hover:bg-red-900 hover:border-red-700 transition"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  )}
                </div>
              ))}
              <button
                type="button"
                onClick={addBatchUrl}
                className="w-full py-2 border border-dashed border-gray-600 rounded-lg text-sm text-gray-400 hover:border-tiktok-cyan hover:text-tiktok-cyan transition flex items-center justify-center gap-2"
              >
                <Plus className="w-4 h-4" />
                Add Another URL
              </button>
            </div>
          </div>
        )}

        {/* Options Toggle */}
        <button
          type="button"
          onClick={() => setShowOptions(!showOptions)}
          className="flex items-center gap-2 text-sm text-gray-400 hover:text-white transition"
        >
          <Settings className="w-4 h-4" />
          {showOptions ? 'Hide' : 'Show'} Advanced Options
        </button>

        {/* Advanced Options */}
        {showOptions && (
          <div className="bg-gray-900 rounded-lg p-4 space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-xs text-gray-400 mb-1">
                  Max Clips
                </label>
                <input
                  type="number"
                  min="1"
                  max="10"
                  value={options.max_clips}
                  onChange={(e) => setOptions({...options, max_clips: parseInt(e.target.value)})}
                  className="w-full bg-gray-800 border border-gray-700 rounded py-2 px-3 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs text-gray-400 mb-1">
                  Caption Style
                </label>
                <select
                  value={options.caption_style}
                  onChange={(e) => setOptions({...options, caption_style: e.target.value})}
                  className="w-full bg-gray-800 border border-gray-700 rounded py-2 px-3 text-sm"
                >
                  <option value="classic">Classic</option>
                  <option value="bold">Bold</option>
                  <option value="minimal">Minimal</option>
                  <option value="neon">Neon</option>
                  <option value="shadow">Shadow</option>
                </select>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-xs text-gray-400 mb-1">
                  Min Duration (s)
                </label>
                <input
                  type="number"
                  min="5"
                  max="60"
                  value={options.min_duration}
                  onChange={(e) => setOptions({...options, min_duration: parseInt(e.target.value)})}
                  className="w-full bg-gray-800 border border-gray-700 rounded py-2 px-3 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs text-gray-400 mb-1">
                  Max Duration (s)
                </label>
                <input
                  type="number"
                  min="15"
                  max="180"
                  value={options.max_duration}
                  onChange={(e) => setOptions({...options, max_duration: parseInt(e.target.value)})}
                  className="w-full bg-gray-800 border border-gray-700 rounded py-2 px-3 text-sm"
                />
              </div>
            </div>

            <label className="flex items-center gap-2 text-sm">
              <input
                type="checkbox"
                checked={options.auto_crop}
                onChange={(e) => setOptions({...options, auto_crop: e.target.checked})}
                className="rounded bg-gray-800 border-gray-700"
              />
              <span className="text-gray-300">Auto-crop to 9:16</span>
            </label>
          </div>
        )}

        {/* Submit Button */}
        <button
          type="submit"
          disabled={loading}
          className="w-full bg-gradient-to-r from-tiktok-red to-pink-600 hover:from-pink-600 hover:to-tiktok-red text-white font-medium py-3 px-4 rounded-lg transition disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
        >
          {loading ? (
            <>
              <Loader2 className="w-4 h-4 animate-spin" />
              Processing...
            </>
          ) : (
            `Generate ${mode === 'batch' ? 'Batch ' : ''}Clips`
          )}
        </button>
      </form>
    </div>
  )
}

export default VideoInput
