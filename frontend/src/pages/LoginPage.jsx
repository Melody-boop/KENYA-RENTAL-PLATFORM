import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import api from "../api";
import "../index.css";

function persistAuthSession(data, emailFallback, remember) {
  const storage = remember ? localStorage : sessionStorage;
  const otherStorage = remember ? sessionStorage : localStorage;

  const token =
    data?.access || data?.token || data?.auth_token || data?.key || "";

  // Remove any previous session from the other storage.
  ["token", "auth_token", "access", "refresh", "user"].forEach((key) => {
    otherStorage.removeItem(key);
  });

  if (token) {
    storage.setItem("token", token);
    storage.setItem("auth_token", token);

    if (data?.access) storage.setItem("access", data.access);
    if (data?.refresh) storage.setItem("refresh", data.refresh);
  }

  const userObj = data?.user || { email: emailFallback };
  storage.setItem("user", JSON.stringify(userObj));
}

export default function LoginPage() {
  const navigate = useNavigate();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [remember, setRemember] = useState(true);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [showPassword, setShowPassword] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");

    const cleanEmail = email.trim();
    if (!cleanEmail || !password) {
      setError("Please enter your email address and password.");
      return;
    }

    setLoading(true);
    try {
      const res = await api.post("/api/auth/login/", {
        email: cleanEmail,
        username: cleanEmail,
        password,
      });
      persistAuthSession(res.data, cleanEmail, remember);
      navigate("/dashboard");
    } catch (err) {
      const data = err.response?.data;
      const msg =
        data?.detail ||
        data?.non_field_errors?.[0] ||
        data?.password?.[0] ||
        data?.email?.[0] ||
        "Invalid email address or password. Please try again.";
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  const handleGoogleLogin = () => {
    const baseUrl = api.defaults?.baseURL || "http://127.0.0.1:8000";
    window.location.href = `${baseUrl.replace(/\/$/, "")}/api/auth/google/`;
  };

  return (
    <main className="auth-page">
      <div className="auth-shell">
        <Link to="/listings" className="auth-brand">
          <span className="auth-brand-icon">KR</span>
          <span>KenyaRentals</span>
        </Link>

        <section className="auth-card" aria-labelledby="login-heading">
          <div className="auth-header">
            <h1 id="login-heading">Welcome Back</h1>
            <p>Sign in to your landlord dashboard</p>
          </div>

          {error && (
            <div className="alert-error" role="alert">
              {error}
            </div>
          )}

          <form className="auth-form" onSubmit={handleSubmit} noValidate>
            <div className="auth-field">
              <label htmlFor="login-email" className="auth-field-label">
                Email Address
              </label>
              <div className="auth-input-wrap">
                <span className="auth-input-icon" aria-hidden="true">
                  ✉
                </span>
                <input
                  id="login-email"
                  type="email"
                  className="auth-input"
                  placeholder="Enter email address"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  autoComplete="email"
                  required
                />
              </div>
            </div>

            <div className="auth-field">
              <label htmlFor="login-password" className="auth-field-label">
                Password
              </label>
             <div className="auth-input-wrap">
  <span className="auth-input-icon" aria-hidden="true">
    *
  </span>

  <input
    id="login-password"
    type={showPassword ? "text" : "password"}
    className="auth-input"
    placeholder="Enter password"
    value={password}
    onChange={(e) => setPassword(e.target.value)}
    autoComplete="current-password"
    required
  />

  <button
    type="button"
    className="auth-password-toggle"
    onClick={() => setShowPassword((prev) => !prev)}
    aria-label={showPassword ? "Hide password" : "Show password"}
  >
    {showPassword ? "Hide" : "Show"}
  </button>
</div>
            </div>

            <div className="auth-check-row">
              <label className="auth-check-label">
                <input
                  type="checkbox"
                  checked={remember}
                  onChange={(e) => setRemember(e.target.checked)}
                />
                <span>Remember me on this device</span>
              </label>

              <Link to="/forgot-password" style={{ fontWeight: 600 }}>
                Forgot password?
              </Link>
            </div>

            <button
              type="submit"
              className="auth-submit-btn"
              disabled={loading}
            >
              {loading ? "Signing In..." : "Sign In to Dashboard"}
            </button>
          </form>

          <div className="auth-divider">OR</div>

          <button
            type="button"
            className="btn auth-google-btn"
            onClick={handleGoogleLogin}
          >
            <span className="auth-google-g">G</span>
            <span>Continue with Google</span>
          </button>

          <p className="auth-footer-text">
            Don&apos;t have a landlord account?{" "}
            <Link to="/register">Create Account</Link>
          </p>
        </section>
      </div>
    </main>
  );
}