import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { videosAPI } from '../services/api';
import { Upload, Video, LogOut, TrendingUp, Trash2 } from 'lucide-react';

export default function Dashboard() {
    const [videos, setVideos] = useState([]);
    const [loading, setLoading] = useState(true);
    const [uploading, setUploading] = useState(false);
    const [uploadProgress, setUploadProgress] = useState(0);
    const { user, logout } = useAuth();
    const navigate = useNavigate();

    useEffect(() => {
        fetchVideos();

        // Poll for updates every 5 seconds
        const interval = setInterval(fetchVideos, 5000);
        return () => clearInterval(interval);
    }, []);

    const fetchVideos = async () => {
        try {
            const response = await videosAPI.list();
            setVideos(response.data.videos);
        } catch (error) {
            console.error('Failed to fetch videos:', error);
        } finally {
            setLoading(false);
        }
    };

    const handleRetry = async (e, videoId) => {
        e.stopPropagation();
        try {
            await videosAPI.reanalyze(videoId);
            fetchVideos(); // Refresh immediately
        } catch (error) {
            console.error('Retry failed:', error);
            alert('Failed to retry analysis');
        }
    };

    const handleDelete = async (e, videoId) => {
        e.stopPropagation();
        if (!window.confirm('Are you sure you want to delete this video? This action cannot be undone.')) {
            return;
        }

        try {
            await videosAPI.delete(videoId);
            // Optimistic update
            setVideos(videos.filter(v => v.id !== videoId));
            // Then refresh to be sure
            fetchVideos();
        } catch (error) {
            console.error('Delete failed:', error);
            alert('Failed to delete video');
        }
    };

    const handleFileUpload = async (e) => {
        const file = e.target.files?.[0];
        if (!file) return;

        setUploading(true);
        setUploadProgress(0);

        try {
            await videosAPI.upload(file, (progressEvent) => {
                const progress = Math.round((progressEvent.loaded * 100) / progressEvent.total);
                setUploadProgress(progress);
            });

            // Refresh video list
            await fetchVideos(); // This will show "pending" immediately
            setUploadProgress(0);
        } catch (error) {
            console.error('Upload failed:', error);
            alert(error.response?.data?.detail || 'Upload failed');
        } finally {
            setUploading(false);
        }
    };

    const getStatusBadge = (status) => {
        const styles = {
            pending: 'bg-yellow-100 text-yellow-800',
            processing: 'bg-blue-100 text-blue-800',
            completed: 'bg-green-100 text-green-800',
            failed: 'bg-red-100 text-red-800',
        };

        return (
            <span className={`px-3 py-1 rounded-full text-sm font-medium ${styles[status]}`}>
                {status.charAt(0).toUpperCase() + status.slice(1)}
            </span>
        );
    };

    const formatFileSize = (bytes) => {
        if (bytes < 1024) return bytes + ' B';
        if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
        return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
    };

    return (
        <div className="min-h-screen bg-gray-50">
            {/* Header */}
            <nav className="bg-white shadow-sm">
                <div className="max-w-7xl mx-auto px-6 py-4 flex justify-between items-center">
                    <div className="flex items-center gap-2 text-2xl font-bold text-purple-600">
                        <Video className="w-8 h-8" />
                        Veyral
                    </div>
                    <div className="flex items-center gap-4">
                        <span className="text-gray-600">{user?.email}</span>
                        <button
                            onClick={logout}
                            className="flex items-center gap-2 px-4 py-2 text-gray-600 hover:text-gray-800 transition"
                        >
                            <LogOut className="w-4 h-4" />
                            Logout
                        </button>
                    </div>
                </div>
            </nav>

            <div className="max-w-7xl mx-auto px-6 py-8">
                {/* Upload Section */}
                <div className="bg-white rounded-xl shadow-sm p-8 mb-8">
                    <h2 className="text-2xl font-bold mb-4">Upload New Video</h2>
                    <div className="border-2 border-dashed border-gray-300 rounded-lg p-12 text-center">
                        <input
                            type="file"
                            accept="video/*"
                            onChange={handleFileUpload}
                            disabled={uploading}
                            className="hidden"
                            id="video-upload"
                        />
                        <label
                            htmlFor="video-upload"
                            className="cursor-pointer flex flex-col items-center"
                        >
                            <Upload className="w-16 h-16 text-gray-400 mb-4" />
                            <p className="text-lg font-medium text-gray-700 mb-2">
                                {uploading ? 'Uploading...' : 'Click to upload video'}
                            </p>
                            <p className="text-sm text-gray-500">
                                MP4, MOV, AVI, MKV, WebM (max 100MB)
                            </p>
                        </label>
                        {uploading && (
                            <div className="mt-4">
                                <div className="w-full bg-gray-200 rounded-full h-2">
                                    <div
                                        className="bg-purple-600 h-2 rounded-full transition-all"
                                        style={{ width: `${uploadProgress}%` }}
                                    />
                                </div>
                                <p className="text-sm text-gray-600 mt-2">{uploadProgress}%</p>
                            </div>
                        )}
                    </div>
                </div>

                {/* Videos List */}
                <div className="bg-white rounded-xl shadow-sm p-8">
                    <h2 className="text-2xl font-bold mb-6">Your Videos</h2>

                    {loading ? (
                        <div className="text-center py-12">
                            <div className="text-gray-500">Loading videos...</div>
                        </div>
                    ) : videos.length === 0 ? (
                        <div className="text-center py-12">
                            <TrendingUp className="w-16 h-16 text-gray-300 mx-auto mb-4" />
                            <p className="text-gray-500">No videos yet. Upload one to get started!</p>
                        </div>
                    ) : (
                        <div className="grid gap-4">
                            {videos.map((video) => (
                                <div
                                    key={video.id}
                                    onClick={() => video.status === 'completed' && navigate(`/video/${video.id}`)}
                                    className={`border rounded-lg p-6 flex flex-col md:flex-row justify-between items-start md:items-center gap-4 ${video.status === 'completed' ? 'cursor-pointer hover:border-purple-500 hover:shadow-md transition' : ''
                                        } ${video.status === 'failed' ? 'border-red-200 bg-red-50' : ''}`}
                                >
                                    <div className="flex items-center gap-4 flex-1">
                                        <Video className={`w-12 h-12 ${video.status === 'failed' ? 'text-red-400' : 'text-purple-600'}`} />
                                        <div>
                                            <h3 className="font-semibold text-lg max-w-[500px] truncate text-black" title={video.filename}>
                                                {video.filename}
                                            </h3>
                                            <p className="text-sm text-gray-500 mb-1">
                                                {formatFileSize(video.file_size)} • {new Date(video.created_at).toLocaleDateString()}
                                            </p>
                                            {video.status === 'failed' && (
                                                <p className="text-xs text-red-600 mt-1 max-w-md break-words">
                                                    Error: {video.error_message?.substring(0, 100)}...
                                                </p>
                                            )}
                                        </div>
                                    </div>
                                    <div className="flex items-center gap-3">
                                        {getStatusBadge(video.status)}
                                        {video.status === 'failed' && (
                                            <button
                                                onClick={(e) => handleRetry(e, video.id)}
                                                className="px-3 py-1 bg-white border border-red-300 text-red-600 rounded-full text-sm hover:bg-red-50"
                                            >
                                                Retry
                                            </button>
                                        )}
                                        <button
                                            onClick={(e) => handleDelete(e, video.id)}
                                            className="p-2 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded-full transition"
                                            title="Delete video"
                                        >
                                            <Trash2 className="w-5 h-5" />
                                        </button>
                                    </div>
                                </div>
                            ))}
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}
