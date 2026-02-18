import { useState, useRef, useEffect } from 'react';
import {
    Wand2, Download, Play, Pause, RotateCcw,
    Sparkles, Zap, Type, Palette, Volume2,
    CheckCircle, XCircle, Loader, Eye
} from 'lucide-react';
import { editorAPI } from '../services/api';

/**
 * AI Video Editor Component
 * Professional canvas-based preview with FFmpeg backend processing
 */
export default function AIVideoEditor({ videoId, analysisId, aiInsights, videoUrl }) {
    const [editOptions, setEditOptions] = useState({
        enhance_hook: true,
        fix_pacing: true,
        add_captions: true,
        apply_effects: true,
        enhance_audio: true
    });

    const [preview, setPreview] = useState(null);
    const [isProcessing, setIsProcessing] = useState(false);
    const [editedVideoUrl, setEditedVideoUrl] = useState(null);
    const [showPreview, setShowPreview] = useState(false);

    const videoRef = useRef(null);
    const canvasRef = useRef(null);
    const [isPlaying, setIsPlaying] = useState(false);
    const [currentTime, setCurrentTime] = useState(0);
    const [overlays, setOverlays] = useState([]);

    // Load edit preview on mount
    useEffect(() => {
        loadEditPreview();
    }, [videoId]);

    // Canvas preview rendering
    useEffect(() => {
        if (showPreview && videoRef.current && canvasRef.current) {
            renderCanvasPreview();
        }
    }, [currentTime, showPreview, overlays]);

    const loadEditPreview = async () => {
        try {
            const response = await editorAPI.getPreview(videoId);
            setPreview(response.data);
            generateOverlaysFromPlan(response.data.edit_plan);
        } catch (error) {
            console.error('Failed to load preview:', error);
        }
    };

    const generateOverlaysFromPlan = (editPlan) => {
        const newOverlays = [];

        // Hook text overlays
        editPlan.hook_enhancements?.forEach(hook => {
            if (hook.type === 'text_overlay') {
                newOverlays.push({
                    type: 'text',
                    text: hook.text,
                    startTime: hook.start_time,
                    endTime: hook.end_time,
                    position: hook.position,
                    style: {
                        fontSize: hook.font_size || 72,
                        color: hook.color || 'white',
                        fontWeight: 'bold',
                        textShadow: '3px 3px 6px rgba(0,0,0,0.8)'
                    }
                });
            }
        });

        // Caption overlays
        editPlan.caption_overlays?.forEach(caption => {
            newOverlays.push({
                type: 'text',
                text: caption.text,
                startTime: caption.start_time,
                endTime: caption.end_time,
                position: 'bottom',
                style: {
                    fontSize: 36,
                    color: 'white',
                    fontWeight: '600',
                    textShadow: '2px 2px 4px rgba(0,0,0,0.9)'
                }
            });
        });

        setOverlays(newOverlays);
    };

    const renderCanvasPreview = () => {
        const video = videoRef.current;
        const canvas = canvasRef.current;

        if (!video || !canvas) return;

        const ctx = canvas.getContext('2d');
        canvas.width = video.videoWidth || 1080;
        canvas.height = video.videoHeight || 1920;

        // Draw video frame
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

        // Apply visual effects preview
        if (editOptions.apply_effects) {
            // Vibrant color grading simulation
            ctx.filter = 'saturate(120%) contrast(110%) brightness(105%)';
            ctx.drawImage(canvas, 0, 0);
            ctx.filter = 'none';
        }

        // Draw text overlays
        overlays.forEach(overlay => {
            if (currentTime >= overlay.startTime && currentTime <= overlay.endTime) {
                ctx.save();

                // Apply text style
                ctx.font = `${overlay.style.fontWeight} ${overlay.style.fontSize}px Arial`;
                ctx.fillStyle = overlay.style.color;
                ctx.textAlign = 'center';
                ctx.textBaseline = 'middle';

                // Calculate position
                let x = canvas.width / 2;
                let y;

                if (overlay.position === 'center') {
                    y = canvas.height / 2;
                } else if (overlay.position === 'top') {
                    y = 100;
                } else {
                    y = canvas.height - 100;
                }

                // Draw shadow
                ctx.shadowColor = 'rgba(0,0,0,0.8)';
                ctx.shadowBlur = 10;
                ctx.shadowOffsetX = 3;
                ctx.shadowOffsetY = 3;

                // Draw text
                ctx.fillText(overlay.text, x, y);

                ctx.restore();
            }
        });
    };

    const handleAutoEdit = async () => {
        setIsProcessing(true);

        try {
            const response = await editorAPI.autoEdit(videoId, analysisId, editOptions);
            setEditedVideoUrl(response.data.download_url);

            // Show success notification
            alert('✅ Video edited successfully! You can now download it.');

        } catch (error) {
            console.error('Auto-edit error:', error);
            // Show the actual error message from the backend if available
            const errorMsg = error.response?.data?.detail || error.message || 'Failed to edit video';
            alert(`❌ Error: ${errorMsg}`);
        } finally {
            setIsProcessing(false);
        }
    };

    const handleDownload = async () => {
        if (!editedVideoUrl) return;

        try {
            // Construct the full URL
            const fullUrl = `http://localhost:8000${editedVideoUrl}`;
            console.log('Downloading from:', fullUrl);

            // Fetch the video file (no auth for now - debugging)
            const response = await fetch(fullUrl);

            console.log('Response status:', response.status);
            console.log('Response headers:', response.headers);

            if (!response.ok) {
                const errorText = await response.text();
                console.error('Download failed:', errorText);
                throw new Error(`Download failed: ${response.status} ${response.statusText}`);
            }

            // Get the blob
            const blob = await response.blob();
            console.log('Blob size:', blob.size, 'bytes');
            console.log('Blob type:', blob.type);

            // Extract filename from URL or create a default one
            const filename = editedVideoUrl.split('/').pop() || `vyral_edited_${Date.now()}.mp4`;
            console.log('Downloading as:', filename);

            // Create download link
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = filename;
            document.body.appendChild(a);
            a.click();

            // Cleanup
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);

            console.log('✅ Download initiated successfully');

        } catch (error) {
            console.error('Download error:', error);
            alert(`❌ Failed to download video: ${error.message}`);
        }
    };

    const togglePreview = () => {
        setShowPreview(!showPreview);
        if (!showPreview) {
            // Start preview
            if (videoRef.current) {
                videoRef.current.play();
                setIsPlaying(true);
            }
        } else {
            // Stop preview
            if (videoRef.current) {
                videoRef.current.pause();
                setIsPlaying(false);
            }
        }
    };

    const togglePlayPause = () => {
        if (videoRef.current) {
            if (isPlaying) {
                videoRef.current.pause();
            } else {
                videoRef.current.play();
            }
            setIsPlaying(!isPlaying);
        }
    };

    const handleTimeUpdate = () => {
        if (videoRef.current) {
            setCurrentTime(videoRef.current.currentTime);
            renderCanvasPreview();
        }
    };

    const resetVideo = () => {
        if (videoRef.current) {
            videoRef.current.currentTime = 0;
            setCurrentTime(0);
        }
    };

    if (!aiInsights || aiInsights.status !== 'ready') {
        return (
            <div className="bg-gradient-to-br from-purple-50 to-pink-50 rounded-xl p-8 text-center border-2 border-purple-200">
                <Wand2 className="w-16 h-16 mx-auto mb-4 text-purple-400" />
                <h3 className="text-xl font-bold text-gray-900 mb-2">
                    AI Video Editor
                </h3>
                <p className="text-gray-600">
                    Complete AI analysis first to unlock auto-editing features
                </p>
            </div>
        );
    }

    return (
        <div className="bg-white rounded-xl shadow-lg overflow-hidden mt-8">
            {/* Header */}
            <div className="bg-gradient-to-r from-purple-600 to-pink-600 p-6">
                <div className="flex items-center gap-3">
                    <Wand2 className="w-8 h-8 text-white" />
                    <div>
                        <h2 className="text-2xl font-bold text-white">
                            AI Video Editor
                        </h2>
                        <p className="text-purple-100">
                            Automatically apply AI recommendations with one click
                        </p>
                    </div>
                </div>
            </div>

            {/* Edit Options */}
            <div className="p-6 bg-gray-50 border-b">
                <h3 className="text-lg font-bold text-gray-900 mb-4">
                    ⚙️ Professional Edit Options
                </h3>

                <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
                    <EditOption
                        icon={<Sparkles className="w-5 h-5" />}
                        label="Enhance Hook"
                        description="Multi-layer animated text + effects"
                        checked={editOptions.enhance_hook}
                        onChange={(checked) => setEditOptions({ ...editOptions, enhance_hook: checked })}
                    />

                    <EditOption
                        icon={<Zap className="w-5 h-5" />}
                        label="Fix Pacing"
                        description="Smart speed + jump cuts"
                        checked={editOptions.fix_pacing}
                        onChange={(checked) => setEditOptions({ ...editOptions, fix_pacing: checked })}
                    />

                    <EditOption
                        icon={<Type className="w-5 h-5" />}
                        label="Add Captions"
                        description="Dynamic word-by-word highlights"
                        checked={editOptions.add_captions}
                        onChange={(checked) => setEditOptions({ ...editOptions, add_captions: checked })}
                    />

                    <EditOption
                        icon={<Palette className="w-5 h-5" />}
                        label="Apply Effects"
                        description="Pro color grade + glitch + grain"
                        checked={editOptions.apply_effects}
                        onChange={(checked) => setEditOptions({ ...editOptions, apply_effects: checked })}
                    />

                    <EditOption
                        icon={<Volume2 className="w-5 h-5" />}
                        label="Enhance Audio"
                        description="Mastering: EQ + compression + limiter"
                        checked={editOptions.enhance_audio}
                        onChange={(checked) => setEditOptions({ ...editOptions, enhance_audio: checked })}
                    />
                </div>
            </div>

            {/* Preview Section */}
            {preview && (
                <div className="p-6 bg-gradient-to-br from-purple-50 to-pink-50 border-b">
                    <div className="flex items-center justify-between mb-4">
                        <h3 className="text-lg font-bold text-gray-900">
                            🎬 Advanced Edit Preview
                        </h3>
                        <button
                            onClick={togglePreview}
                            className="flex items-center gap-2 px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition shadow-md"
                        >
                            <Eye className="w-4 h-4" />
                            {showPreview ? 'Hide Preview' : 'Show Preview'}
                        </button>
                    </div>

                    {showPreview && (
                        <div className="bg-black rounded-lg overflow-hidden mb-4">
                            <div className="relative aspect-video max-w-2xl mx-auto">
                                {/* Hidden video element */}
                                <video
                                    ref={videoRef}
                                    src={videoUrl}
                                    onTimeUpdate={handleTimeUpdate}
                                    className="hidden"
                                />

                                {/* Canvas preview */}
                                <canvas
                                    ref={canvasRef}
                                    className="w-full h-full object-contain"
                                />

                                {/* Preview controls */}
                                <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/80 to-transparent p-4">
                                    <div className="flex items-center gap-4">
                                        <button
                                            onClick={togglePlayPause}
                                            className="p-2 bg-white/20 hover:bg-white/30 rounded-full transition"
                                        >
                                            {isPlaying ? (
                                                <Pause className="w-6 h-6 text-white" />
                                            ) : (
                                                <Play className="w-6 h-6 text-white" />
                                            )}
                                        </button>

                                        <button
                                            onClick={resetVideo}
                                            className="p-2 bg-white/20 hover:bg-white/30 rounded-full transition"
                                        >
                                            <RotateCcw className="w-5 h-5 text-white" />
                                        </button>

                                        <div className="flex-1 text-white text-sm">
                                            {currentTime.toFixed(1)}s
                                        </div>

                                        <div className="text-yellow-400 text-sm font-semibold">
                                            ⚡ Live Preview
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </div>
                    )}

                    {/* Advanced Features List */}
                    {preview.preview_data?.features && (
                        <div className="bg-white rounded-lg p-5 mb-4 border-2 border-purple-200">
                            <div className="text-sm font-bold text-purple-700 mb-3 flex items-center gap-2">
                                <Sparkles className="w-4 h-4" />
                                ADVANCED FEATURES APPLIED
                            </div>
                            <div className="grid md:grid-cols-2 gap-2">
                                {preview.preview_data.features.map((feature, idx) => (
                                    <div key={idx} className="flex items-center gap-2 text-sm text-gray-700">
                                        <CheckCircle className="w-4 h-4 text-green-500 flex-shrink-0" />
                                        <span>{feature}</span>
                                    </div>
                                ))}
                            </div>
                        </div>
                    )}

                    {/* Edit Statistics */}
                    <div className="grid md:grid-cols-3 gap-4">
                        <div className="bg-white rounded-lg p-4 border-2 border-green-200">
                            <div className="text-sm font-semibold text-green-700 mb-2">
                                ✅ Total Edits
                            </div>
                            <div className="text-3xl font-bold text-green-600">
                                {preview.preview_data?.total_edits || 0}
                            </div>
                            <div className="text-xs text-green-600 mt-1">
                                Professional enhancements
                            </div>
                        </div>

                        <div className="bg-white rounded-lg p-4 border-2 border-purple-200">
                            <div className="text-sm font-semibold text-purple-700 mb-2">
                                📈 Viral Score Boost
                            </div>
                            <div className="text-2xl font-bold text-purple-600">
                                {preview.preview_data?.estimated_improvement || '+35-50'}
                            </div>
                            <div className="text-xs text-purple-600 mt-1">
                                Expected improvement
                            </div>
                        </div>

                        <div className="bg-white rounded-lg p-4 border-2 border-blue-200">
                            <div className="text-sm font-semibold text-blue-700 mb-2">
                                ⏱️ Processing Time
                            </div>
                            <div className="text-2xl font-bold text-blue-600">
                                {preview.preview_data?.processing_time || '30-90s'}
                            </div>
                            <div className="text-xs text-blue-600 mt-1">
                                Rendering duration
                            </div>
                        </div>
                    </div>

                    {/* Detailed Edit Breakdown */}
                    {preview.preview_data?.edit_details && (
                        <div className="mt-4 bg-white rounded-lg p-4 border border-gray-200">
                            <div className="text-sm font-semibold text-gray-700 mb-3">
                                📊 Edit Breakdown
                            </div>
                            <div className="grid grid-cols-2 md:grid-cols-5 gap-3 text-center">
                                <div>
                                    <div className="text-2xl font-bold text-purple-600">
                                        {preview.preview_data.edit_details.hook_layers}
                                    </div>
                                    <div className="text-xs text-gray-600">Hook Layers</div>
                                </div>
                                <div>
                                    <div className="text-2xl font-bold text-pink-600">
                                        {preview.preview_data.edit_details.visual_effects}
                                    </div>
                                    <div className="text-xs text-gray-600">Visual FX</div>
                                </div>
                                <div>
                                    <div className="text-2xl font-bold text-yellow-600">
                                        {preview.preview_data.edit_details.dynamic_captions}
                                    </div>
                                    <div className="text-xs text-gray-600">Captions</div>
                                </div>
                                <div>
                                    <div className="text-2xl font-bold text-blue-600">
                                        {preview.preview_data.edit_details.audio_stages}
                                    </div>
                                    <div className="text-xs text-gray-600">Audio Stages</div>
                                </div>
                                <div>
                                    <div className="text-2xl font-bold text-green-600">
                                        {preview.preview_data.edit_details.transitions}
                                    </div>
                                    <div className="text-xs text-gray-600">Transitions</div>
                                </div>
                            </div>
                        </div>
                    )}
                </div>
            )}

            {/* Action Buttons */}
            <div className="p-6 bg-gray-50">
                <div className="flex items-center gap-4">
                    <button
                        onClick={handleAutoEdit}
                        disabled={isProcessing}
                        className="flex-1 flex items-center justify-center gap-3 px-6 py-4 bg-gradient-to-r from-purple-600 to-pink-600 text-white rounded-xl font-bold text-lg hover:from-purple-700 hover:to-pink-700 transition disabled:opacity-50 disabled:cursor-not-allowed shadow-lg"
                    >
                        {isProcessing ? (
                            <>
                                <Loader className="w-6 h-6 animate-spin" />
                                Processing...
                            </>
                        ) : (
                            <>
                                <Wand2 className="w-6 h-6" />
                                Auto-Edit Video
                            </>
                        )}
                    </button>

                    {editedVideoUrl && (
                        <button
                            onClick={handleDownload}
                            className="flex items-center gap-2 px-6 py-4 bg-green-600 text-white rounded-xl font-bold hover:bg-green-700 transition shadow-lg"
                        >
                            <Download className="w-6 h-6" />
                            Download Video
                        </button>
                    )}
                </div>

                {isProcessing && (
                    <div className="mt-4 bg-blue-50 rounded-lg p-4 border border-blue-200">
                        <div className="flex items-center gap-3">
                            <Loader className="w-5 h-5 text-blue-600 animate-spin" />
                            <div className="text-sm text-blue-700">
                                <div className="font-semibold">Processing your video...</div>
                                <div>This may take 30-60 seconds depending on video length</div>
                            </div>
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
}

// Edit Option Component
function EditOption({ icon, label, description, checked, onChange }) {
    return (
        <div className="bg-white rounded-lg p-4 border-2 border-gray-200 hover:border-purple-300 transition">
            <label className="flex items-start gap-3 cursor-pointer">
                <input
                    type="checkbox"
                    checked={checked}
                    onChange={(e) => onChange(e.target.checked)}
                    className="mt-1 w-5 h-5 text-purple-600 rounded focus:ring-purple-500"
                />
                <div className="flex-1">
                    <div className="flex items-center gap-2 mb-1">
                        <span className="text-purple-600">{icon}</span>
                        <span className="font-semibold text-gray-900">{label}</span>
                    </div>
                    <p className="text-sm text-gray-600">{description}</p>
                </div>
            </label>
        </div>
    );
}
