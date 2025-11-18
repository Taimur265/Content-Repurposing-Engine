import React, { useState } from 'react'
import { Download, Play, Clock, Zap, ChevronDown, ChevronUp } from 'lucide-react'

function ClipGallery({ clips, jobId }) {
  const [expandedClip, setExpandedClip] = useState(null)

  const downloadClip = (clipId) => {
    window.open(`/api/clips/${clipId}/download`, '_blank')
  }

  const formatDuration = (seconds) => {
    const mins = Math.floor(seconds / 60)
    const secs = Math.floor(seconds % 60)
    return `${mins}:${secs.toString().padStart(2, '0')}`
  }

  const getHookTypeColor = (type) => {
    const colors = {
      hook: 'bg-tiktok-red',
      emotional_peak: 'bg-pink-500',
      key_insight: 'bg-blue-500',
      controversial: 'bg-orange-500',
      funny: 'bg-green-500'
    }
    return colors[type] || 'bg-gray-500'
  }

  return (
    <div className="bg-gray-800 rounded-xl p-6">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold">Generated Clips</h3>
        <span className="text-sm text-gray-400">{clips.length} clips</span>
      </div>

      <div className="space-y-4">
        {clips.map((clip, index) => (
          <div
            key={clip.clip_id}
            className="bg-gray-900 rounded-lg overflow-hidden"
          >
            {/* Clip Header */}
            <div className="p-4">
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-2">
                    <span className="text-sm font-medium">Clip {index + 1}</span>
                    <span className={`text-xs px-2 py-0.5 rounded ${getHookTypeColor(clip.viral_moment.hook_type)}`}>
                      {clip.viral_moment.hook_type.replace('_', ' ')}
                    </span>
                  </div>

                  <div className="flex items-center gap-4 text-sm text-gray-400">
                    <span className="flex items-center gap-1">
                      <Clock className="w-3 h-3" />
                      {formatDuration(clip.duration)}
                    </span>
                    <span className="flex items-center gap-1">
                      <Zap className="w-3 h-3" />
                      Score: {clip.viral_moment.score}
                    </span>
                  </div>
                </div>

                <button
                  onClick={() => downloadClip(clip.clip_id)}
                  className="p-2 bg-tiktok-cyan text-black rounded-lg hover:bg-cyan-400 transition"
                >
                  <Download className="w-4 h-4" />
                </button>
              </div>

              {/* Expand/Collapse Button */}
              <button
                onClick={() => setExpandedClip(expandedClip === clip.clip_id ? null : clip.clip_id)}
                className="mt-3 flex items-center gap-1 text-xs text-gray-400 hover:text-white transition"
              >
                {expandedClip === clip.clip_id ? (
                  <>
                    <ChevronUp className="w-3 h-3" />
                    Hide details
                  </>
                ) : (
                  <>
                    <ChevronDown className="w-3 h-3" />
                    Show details
                  </>
                )}
              </button>
            </div>

            {/* Expanded Details */}
            {expandedClip === clip.clip_id && (
              <div className="px-4 pb-4 border-t border-gray-800 pt-4">
                {/* Video Preview */}
                <div className="mb-4">
                  <div className="aspect-[9/16] max-h-96 bg-black rounded-lg overflow-hidden mx-auto w-fit">
                    <video
                      src={`/api/clips/${clip.clip_id}/download`}
                      controls
                      className="w-full h-full object-contain"
                      poster={clip.thumbnail ? `/api/clips/${clip.clip_id}/thumbnail` : undefined}
                    >
                      Your browser does not support video playback.
                    </video>
                  </div>
                </div>

                {/* Viral Moment Details */}
                <div className="space-y-3">
                  <div>
                    <label className="text-xs text-gray-500 uppercase tracking-wide">
                      Why it's viral
                    </label>
                    <p className="text-sm text-gray-300 mt-1">
                      {clip.viral_moment.reason}
                    </p>
                  </div>

                  <div>
                    <label className="text-xs text-gray-500 uppercase tracking-wide">
                      Transcript
                    </label>
                    <p className="text-sm text-gray-400 mt-1 italic">
                      "{clip.viral_moment.transcript_segment}"
                    </p>
                  </div>

                  <div className="flex gap-4 text-xs text-gray-500">
                    <span>
                      Start: {formatDuration(clip.viral_moment.start_time)}
                    </span>
                    <span>
                      End: {formatDuration(clip.viral_moment.end_time)}
                    </span>
                  </div>
                </div>
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Download All Button */}
      {clips.length > 1 && (
        <div className="mt-4 pt-4 border-t border-gray-700">
          <button
            onClick={() => clips.forEach(clip => downloadClip(clip.clip_id))}
            className="w-full py-2 bg-gray-700 hover:bg-gray-600 rounded-lg text-sm transition flex items-center justify-center gap-2"
          >
            <Download className="w-4 h-4" />
            Download All Clips
          </button>
        </div>
      )}
    </div>
  )
}

export default ClipGallery
