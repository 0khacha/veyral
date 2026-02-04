import { useState } from 'react';
import { useNavigate, useLocation, Link } from 'react-router-dom';
import api from '../services/api';
import { ShieldCheck } from 'lucide-react';

export default function VerifyEmail() {
    const [otp, setOtp] = useState('');
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);
    const [success, setSuccess] = useState(false);
    const navigate = useNavigate();
    const location = useLocation();

    // Get email from router state (passed from Register/Login) or localStorage
    const [email, setEmail] = useState(location.state?.email || '');

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        setLoading(true);

        try {
            await api.post('/auth/verify-email', { email, otp });
            setSuccess(true);
            setTimeout(() => {
                navigate('/login');
            }, 3000);
        } catch (err) {
            setError(err.response?.data?.detail || 'Verification failed. Please try again.');
        } finally {
            setLoading(false);
        }
    };

    const handleResend = async () => {
        if (!email) {
            setError('Email is missing.');
            return;
        }
        try {
            await api.post('/auth/resend-otp', { email });
            alert('Verification code resent! Check your email.');
        } catch (err) {
            setError(err.response?.data?.detail || 'Failed to resend OTP.');
        }
    };

    if (!email) {
        return (
            <div className="min-h-screen bg-gradient-to-br from-blue-900 via-purple-900 to-pink-900 flex items-center justify-center p-6">
                <div className="bg-white rounded-2xl shadow-2xl p-8 w-full max-w-md text-center">
                    <h2 className="text-2xl font-bold text-gray-800 mb-4">Email Required</h2>
                    <p className="mb-4">Please login or register to verify your email.</p>
                    <Link to="/login" className="text-purple-600 font-semibold hover:underline">Go to Login</Link>
                </div>
            </div>
        )
    }

    return (
        <div className="min-h-screen bg-gradient-to-br from-blue-900 via-purple-900 to-pink-900 flex items-center justify-center p-6">
            <div className="bg-white rounded-2xl shadow-2xl p-8 w-full max-w-md">
                <div className="flex items-center justify-center gap-2 mb-8">
                    <ShieldCheck className="w-10 h-10 text-purple-600" />
                    <h1 className="text-3xl font-bold text-gray-800">Verify Email</h1>
                </div>

                {success ? (
                    <div className="bg-green-50 border border-green-200 text-green-700 px-4 py-3 rounded-lg text-center">
                        <p className="font-bold">Email Verified!</p>
                        <p>Redirecting to login...</p>
                    </div>
                ) : (
                    <>
                        <p className="text-gray-600 mb-6 text-center">
                            We sent a verification code to <strong>{email}</strong>.<br />
                            Please enter it below.
                        </p>

                        {error && (
                            <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg mb-6">
                                {error}
                            </div>
                        )}

                        <form onSubmit={handleSubmit} className="space-y-6">
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-2">
                                    Verification Code
                                </label>
                                <input
                                    type="text"
                                    value={otp}
                                    onChange={(e) => setOtp(e.target.value)}
                                    required
                                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent text-center text-2xl tracking-widest"
                                    placeholder="123456"
                                    maxLength={6}
                                />
                            </div>

                            <button
                                type="submit"
                                disabled={loading}
                                className="w-full bg-gradient-to-r from-purple-600 to-pink-600 text-white py-3 rounded-lg font-semibold hover:shadow-lg transition disabled:opacity-50"
                            >
                                {loading ? 'Verifying...' : 'Verify Email'}
                            </button>
                        </form>

                        <div className="mt-6 text-center">
                            <button
                                onClick={handleResend}
                                className="text-purple-600 font-semibold hover:underline text-sm"
                            >
                                Resend Code
                            </button>
                        </div>
                    </>
                )}
            </div>
        </div>
    );
}
