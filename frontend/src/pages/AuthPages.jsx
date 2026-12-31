import React, { useEffect, useRef, useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { Sparkles, Eye, EyeOff, ArrowLeft } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { apiFetch } from '../services/api';

const GOOGLE_CLIENT_ID = import.meta.env.VITE_GOOGLE_CLIENT_ID || '';

function AuthShell({ title, subtitle, children }) {
  return (
    <div className="min-h-screen flex flex-col justify-center px-4 py-12">
      <div className="max-w-md w-full mx-auto space-y-6">
        <div className="text-center space-y-2">
          <Link to="/" className="inline-flex items-center gap-2 text-xs text-slate-400 hover:text-amber-300 mb-2">
            <ArrowLeft className="w-3.5 h-3.5" /> Back to Home
          </Link>
          <div className="flex items-center justify-center gap-2">
            <Sparkles className="w-6 h-6 text-amber-400" />
            <span className="font-display text-2xl font-bold gold-gradient-text">VEDIC AI</span>
          </div>
          <h1 className="text-xl font-semibold text-white">{title}</h1>
          <p className="text-xs text-slate-400">{subtitle}</p>
        </div>
        <div className="cosmic-card rounded-3xl p-6 sm:p-8">{children}</div>
      </div>
    </div>
  );
}

export function LoginPage() {
  const [form, setForm] = useState({ email: '', password: '', remember_me: false });
  const [showPw, setShowPw] = useState(false);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { login, googleLogin } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const googleBtnRef = useRef(null);

  useEffect(() => {
    if (!GOOGLE_CLIENT_ID || !googleBtnRef.current) return;
    const initGoogle = () => {
      if (!window.google?.accounts?.id || !googleBtnRef.current) return;
      window.google.accounts.id.initialize({
        client_id: GOOGLE_CLIENT_ID,
        callback: async (response) => {
          try {
            const u = await googleLogin(response.credential);
            navigate(u.role === 'ADMIN' || u.role === 'SUPER_ADMIN' ? '/admin' : '/dashboard', { replace: true });
          } catch (err) {
            setError(err.message || 'Google sign-in failed');
          }
        },
      });
      window.google.accounts.id.renderButton(googleBtnRef.current, {
        theme: 'filled_black',
        size: 'large',
        width: '100%',
      });
    };

    if (window.google?.accounts?.id) {
      initGoogle();
    } else {
      const script = document.createElement('script');
      script.src = 'https://accounts.google.com/gsi/client';
      script.async = true;
      script.defer = true;
      script.onload = initGoogle;
      document.body.appendChild(script);
    }
  }, [googleLogin, navigate]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const user = await login(form);
      const from = location.state?.from?.pathname;
      if (from) {
        navigate(from, { replace: true });
      } else if (user.role === 'ADMIN' || user.role === 'SUPER_ADMIN') {
        navigate('/admin', { replace: true });
      } else {
        navigate('/dashboard', { replace: true });
      }
    } catch (err) {
      setError(err.message || 'Login failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <AuthShell title="Welcome Back" subtitle="Sign in to access your personal Kundli & AI Astrologer">
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-xs text-slate-300 mb-1">Email Address</label>
          <input
            type="email"
            required
            value={form.email}
            onChange={(e) => setForm({ ...form, email: e.target.value })}
            placeholder="you@example.com"
            className="w-full px-3.5 py-2.5 rounded-xl bg-cosmic-950/80 border border-amber-400/25 text-sm text-white focus:outline-none focus:border-amber-400"
          />
        </div>
        <div>
          <label className="block text-xs text-slate-300 mb-1">Password</label>
          <div className="relative">
            <input
              type={showPw ? 'text' : 'password'}
              required
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
              className="w-full px-3.5 py-2.5 pr-10 rounded-xl bg-cosmic-950/80 border border-amber-400/25 text-sm text-white focus:outline-none focus:border-amber-400"
            />
            <button
              type="button"
              onClick={() => setShowPw(!showPw)}
              className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-white"
            >
              {showPw ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
            </button>
          </div>
        </div>

        <div className="flex items-center justify-between text-xs">
          <label className="flex items-center gap-2 text-slate-300 cursor-pointer">
            <input
              type="checkbox"
              checked={form.remember_me}
              onChange={(e) => setForm({ ...form, remember_me: e.target.checked })}
              className="rounded border-amber-400/40 bg-cosmic-950 text-amber-400"
            />
            Remember me
          </label>
          <Link to="/forgot-password" className="text-amber-300 hover:underline">
            Forgot password?
          </Link>
        </div>

        {error && <p className="text-xs text-rose-400 bg-rose-500/10 border border-rose-500/25 rounded-lg px-3 py-2">{error}</p>}

        <button
          type="submit"
          disabled={loading}
          className="w-full py-3 rounded-xl bg-gradient-to-r from-amber-400 to-amber-500 text-cosmic-950 font-semibold text-sm shadow-cosmic hover:brightness-110 transition disabled:opacity-60"
        >
          {loading ? 'Signing In...' : 'Sign In'}
        </button>

        {GOOGLE_CLIENT_ID && (
          <div className="pt-2 space-y-2">
            <div className="flex items-center gap-2 text-[11px] text-slate-500">
              <div className="flex-1 h-px bg-white/10" />
              <span>or</span>
              <div className="flex-1 h-px bg-white/10" />
            </div>
            <div ref={googleBtnRef} className="flex justify-center" />
          </div>
        )}

        <p className="text-center text-xs text-slate-400 pt-2">
          Don&apos;t have an account?{' '}
          <Link to="/register" className="text-amber-300 font-medium hover:underline">
            Register Free
          </Link>
        </p>
      </form>
    </AuthShell>
  );
}

export function RegisterPage() {
  const [form, setForm] = useState({
    full_name: '',
    email: '',
    mobile_number: '',
    password: '',
    confirm_password: '',
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { register } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    if (form.password !== form.confirm_password) {
      setError('Passwords do not match.');
      return;
    }
    setLoading(true);
    try {
      await register(form);
      navigate('/dashboard', { replace: true });
    } catch (err) {
      setError(err.message || 'Registration failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <AuthShell title="Create Your Free Account" subtitle="100% Free to Access – No Subscription Required.">
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-xs text-slate-300 mb-1">Full Name</label>
          <input
            type="text"
            required
            value={form.full_name}
            onChange={(e) => setForm({ ...form, full_name: e.target.value })}
            placeholder="Your full name"
            className="w-full px-3.5 py-2.5 rounded-xl bg-cosmic-950/80 border border-amber-400/25 text-sm text-white focus:outline-none focus:border-amber-400"
          />
        </div>
        <div>
          <label className="block text-xs text-slate-300 mb-1">Email Address</label>
          <input
            type="email"
            required
            value={form.email}
            onChange={(e) => setForm({ ...form, email: e.target.value })}
            placeholder="you@example.com"
            className="w-full px-3.5 py-2.5 rounded-xl bg-cosmic-950/80 border border-amber-400/25 text-sm text-white focus:outline-none focus:border-amber-400"
          />
        </div>
        <div>
          <label className="block text-xs text-slate-300 mb-1">Mobile Number (Optional)</label>
          <input
            type="tel"
            value={form.mobile_number}
            onChange={(e) => setForm({ ...form, mobile_number: e.target.value })}
            placeholder="+880 / +91 ..."
            className="w-full px-3.5 py-2.5 rounded-xl bg-cosmic-950/80 border border-amber-400/25 text-sm text-white focus:outline-none focus:border-amber-400"
          />
        </div>
        <div>
          <label className="block text-xs text-slate-300 mb-1">Password (min 8 chars)</label>
          <input
            type="password"
            required
            minLength={8}
            value={form.password}
            onChange={(e) => setForm({ ...form, password: e.target.value })}
            className="w-full px-3.5 py-2.5 rounded-xl bg-cosmic-950/80 border border-amber-400/25 text-sm text-white focus:outline-none focus:border-amber-400"
          />
        </div>
        <div>
          <label className="block text-xs text-slate-300 mb-1">Confirm Password</label>
          <input
            type="password"
            required
            minLength={8}
            value={form.confirm_password}
            onChange={(e) => setForm({ ...form, confirm_password: e.target.value })}
            className="w-full px-3.5 py-2.5 rounded-xl bg-cosmic-950/80 border border-amber-400/25 text-sm text-white focus:outline-none focus:border-amber-400"
          />
        </div>

        {error && <p className="text-xs text-rose-400 bg-rose-500/10 border border-rose-500/25 rounded-lg px-3 py-2">{error}</p>}

        <button
          type="submit"
          disabled={loading}
          className="w-full py-3 rounded-xl bg-gradient-to-r from-amber-400 to-amber-500 text-cosmic-950 font-semibold text-sm shadow-cosmic hover:brightness-110 transition disabled:opacity-60"
        >
          {loading ? 'Creating Account...' : 'Create Free Account'}
        </button>

        <p className="text-center text-xs text-slate-400 pt-2">
          Already registered?{' '}
          <Link to="/login" className="text-amber-300 font-medium hover:underline">
            Sign In
          </Link>
        </p>
      </form>
    </AuthShell>
  );
}

export function ForgotPasswordPage() {
  const [email, setEmail] = useState('');
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const data = await apiFetch('/api/auth/forgot-password', {
        method: 'POST',
        body: { email },
        skipAuth: true,
      });
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <AuthShell title="Forgot Password" subtitle="Request a secure password reset token">
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-xs text-slate-300 mb-1">Registered Email</label>
          <input
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="w-full px-3.5 py-2.5 rounded-xl bg-cosmic-950/80 border border-amber-400/25 text-sm text-white focus:outline-none focus:border-amber-400"
          />
        </div>
        {error && <p className="text-xs text-rose-400">{error}</p>}
        {result && (
          <div className="text-xs text-emerald-200 bg-emerald-500/10 border border-emerald-400/30 rounded-xl p-3 space-y-2">
            <p>{result.message}</p>
            {result.dev_reset_token && (
              <Link
                to={`/reset-password?token=${encodeURIComponent(result.dev_reset_token)}`}
                className="inline-block text-amber-300 underline font-medium"
              >
                Development Mode: Proceed to Reset Password →
              </Link>
            )}
          </div>
        )}
        <button
          type="submit"
          disabled={loading}
          className="w-full py-3 rounded-xl bg-amber-400 text-cosmic-950 font-semibold text-sm"
        >
          {loading ? 'Sending...' : 'Send Reset Link'}
        </button>
        <p className="text-center text-xs text-slate-400">
          <Link to="/login" className="text-amber-300 hover:underline">Back to Sign In</Link>
        </p>
      </form>
    </AuthShell>
  );
}

export function ResetPasswordPage() {
  const params = new URLSearchParams(window.location.search);
  const [form, setForm] = useState({
    token: params.get('token') || '',
    new_password: '',
    confirm_password: '',
  });
  const [msg, setMsg] = useState('');
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setMsg('');
    try {
      const data = await apiFetch('/api/auth/reset-password', {
        method: 'POST',
        body: form,
        skipAuth: true,
      });
      setMsg(data.message);
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <AuthShell title="Reset Password" subtitle="Set a strong new password for your VEDIC AI account">
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-xs text-slate-300 mb-1">Reset Token</label>
          <input
            type="text"
            required
            value={form.token}
            onChange={(e) => setForm({ ...form, token: e.target.value })}
            className="w-full px-3.5 py-2.5 rounded-xl bg-cosmic-950/80 border border-amber-400/25 text-sm text-white"
          />
        </div>
        <div>
          <label className="block text-xs text-slate-300 mb-1">New Password</label>
          <input
            type="password"
            required
            minLength={8}
            value={form.new_password}
            onChange={(e) => setForm({ ...form, new_password: e.target.value })}
            className="w-full px-3.5 py-2.5 rounded-xl bg-cosmic-950/80 border border-amber-400/25 text-sm text-white"
          />
        </div>
        <div>
          <label className="block text-xs text-slate-300 mb-1">Confirm New Password</label>
          <input
            type="password"
            required
            minLength={8}
            value={form.confirm_password}
            onChange={(e) => setForm({ ...form, confirm_password: e.target.value })}
            className="w-full px-3.5 py-2.5 rounded-xl bg-cosmic-950/80 border border-amber-400/25 text-sm text-white"
          />
        </div>
        {error && <p className="text-xs text-rose-400">{error}</p>}
        {msg && (
          <div className="text-xs text-emerald-300 bg-emerald-500/10 p-3 rounded-xl">
            {msg} — <Link to="/login" className="underline text-amber-300">Sign In now</Link>
          </div>
        )}
        <button type="submit" className="w-full py-3 rounded-xl bg-amber-400 text-cosmic-950 font-semibold text-sm">
          Update Password
        </button>
      </form>
    </AuthShell>
  );
}
