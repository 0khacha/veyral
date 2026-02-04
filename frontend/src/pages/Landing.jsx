import { Link } from 'react-router-dom';
import { Video, TrendingUp, Zap } from 'lucide-react';

export default function Landing() {
    return (
        <div className="min-h-screen bg-gradient-to-br from-blue-900 via-purple-900 to-pink-900">
            <nav className="p-6">
                <div className="max-w-7xl mx-auto flex justify-between items-center">
                    <div className="flex items-center gap-2 text-white text-2xl font-bold">
                        <Video className="w-8 h-8" />
                        Veyral
                    </div>
                    <div className="flex gap-4">
                        <Link
                            to="/login"
                            className="px-6 py-2 text-white hover:text-gray-200 transition"
                        >
                            Login
                        </Link>
                        <Link
                            to="/register"
                            className="px-6 py-2 bg-white text-purple-900 rounded-lg font-semibold hover:bg-gray-100 transition"
                        >
                            Get Started
                        </Link>
                    </div>
                </div>
            </nav>

            <div className="max-w-7xl mx-auto px-6 py-20">
                <div className="text-center text-white">
                    <h1 className="text-6xl font-bold mb-6">
                        Optimize Your Videos for
                        <span className="text-transparent bg-clip-text bg-gradient-to-r from-pink-400 to-yellow-400">
                            {' '}Maximum Virality
                        </span>
                    </h1>
                    <p className="text-xl text-gray-300 mb-12 max-w-3xl mx-auto">
                        AI-powered analysis that tells you exactly how to make your short-form
                        content go viral. Get actionable recommendations in seconds.
                    </p>
                    <Link
                        to="/register"
                        className="inline-block px-8 py-4 bg-gradient-to-r from-pink-500 to-yellow-500 text-white text-lg font-bold rounded-lg hover:shadow-2xl transition transform hover:scale-105"
                    >
                        Start Analyzing Free
                    </Link>
                </div>

                <div className="grid md:grid-cols-3 gap-8 mt-20">
                    <div className="bg-white/10 backdrop-blur-lg rounded-xl p-8 text-white">
                        <TrendingUp className="w-12 h-12 mb-4 text-pink-400" />
                        <h3 className="text-2xl font-bold mb-3">Hook Analysis</h3>
                        <p className="text-gray-300">
                            Optimize your first 3 seconds with face detection, text overlay
                            analysis, and motion tracking.
                        </p>
                    </div>

                    <div className="bg-white/10 backdrop-blur-lg rounded-xl p-8 text-white">
                        <Zap className="w-12 h-12 mb-4 text-yellow-400" />
                        <h3 className="text-2xl font-bold mb-3">Pacing Score</h3>
                        <p className="text-gray-300">
                            Get insights on cuts per second, scene changes, and retention
                            drop-off points.
                        </p>
                    </div>

                    <div className="bg-white/10 backdrop-blur-lg rounded-xl p-8 text-white">
                        <Video className="w-12 h-12 mb-4 text-blue-400" />
                        <h3 className="text-2xl font-bold mb-3">Caption Optimization</h3>
                        <p className="text-gray-300">
                            Analyze hashtags, keywords, and text overlays for maximum
                            engagement.
                        </p>
                    </div>
                </div>
            </div>
        </div>
    );
}
