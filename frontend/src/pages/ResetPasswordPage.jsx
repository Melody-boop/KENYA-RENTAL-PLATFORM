import { useState } from "react";
import { Link, useLocation, useNavigate, useSearchParams } from "react-router-dom";
import api from "../api";
import "../index.css";

export default function ResetPasswordPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const [searchParams] = useSearchParams();

  const state = location.state || {};
  const tokenFromUrl = searchParams.get("token") || "";
  const emailFromUrl = searchParams.get("email") || "";

  const [token, setToken] = useState(state.token || tokenFromUrl);
  const [identifier, setIdentifier] = useState(
    state.identifier || emailFromUrl || ""
  );
  const [code, setCode] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleReset = async (e) => {
    e.preventDefault();
    setError("");

    if (!token && (!identifier.trim() || !code.trim())) {
      setError("Please enter your email/phone and the 6-digit reset code.");
      return;
    }

    if (newPassword.length < 6) {
      setError("New password must be at least 6 characters.");
      return;
    }

    if (newPassword !== confirmPassword) {
      setError("Passwords do not match.");
      return;
    }

    setLoading(true);
    try {
      await api.post("/api/auth/reset-password/", {
        token: token.trim() || undefined,
        identifier: identifier.trim() || undefined,
        code: code.trim() || undefined,
        new_password: newPassword,
        confirm_password: confirmPassword,
      });

      navigate("/login", {
        state: {
          notice: "Password reset successful. Sign in with your new password.",
        },
      });
    } catch (err) {
      const data = err.response?.data;
      setError(
        data?.detail ||
          data?.new_password?.[0] ||
          data?.confirm_password?.[0] ||
          "Could not reset password. Check your code and try again."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="auth-page">
      <div className="auth-shell">
        <Link to="/listings" className="auth-brand">
          <span className="auth-brand-icon">KR</span>
          <span>KenyaRentals</span>
        </Link>

        <section className="auth-card" aria-labelledby="reset-heading">
          <div className="auth-header">
            <h1 id="reset-heading">Set New Password</h1>
            <p>Enter your reset code or use your link to choose a new password</p>
          </div>

          {error && (
            <div className="alert-error" role="alert">
              {error}
            </div>
          )}

          <form className="auth-form" onSubmit={handleReset} noValidate>
            {!token && (
              <>
                <div className="auth-field">
                  <label htmlFor="reset-id" className="auth-field-label">
                    Email or Phone Number
                  </label>
                  <div className="auth-input-wrap">
                    <span className="auth-input-icon" aria-hidden="true">
                      @
                    </span>
                    <input
                      id="reset-id"
                      type="text"
                      className="auth-input"
                      placeholder="landlord@example.com or 2547XXXXXXXX"
                      value={identifier}
                      onChange={(e) => setIdentifier(e.target.value)}
                      required
                    />
                  </div>
                </div>

                <div className="auth-field">
                  <label htmlFor="reset-code" className="auth-field-label">
                    6-Digit Reset Code
                  </label>
                  <div className="auth-input-wrap">
                    <span className="auth-input-icon" aria-hidden="true">
                      #
                    </span>
                    <input
                      id="reset-code"
                      type="text"
                      inputMode="numeric"
                      className="auth-input"
                      placeholder="123456"
                      value={code}
                      onChange={(e) => setCode(e.target.value)}
                      required
                    />
                  </div>
                </div>
              </>
            )}

            <div className="auth-field">
              <label htmlFor="reset-new-pw" className="auth-field-label">
                New Password
              </label>
              <div className="auth-input-wrap">
                <span className="auth-input-icon" aria-hidden="true">
                  *
                </span>
                <input
                  id="reset-new-pw"
                  type="password"
                  className="auth-input"
                  placeholder="Enter new password"
                  value={newPassword}
                  onChange={(e) => setNewPassword(e.target.value)}
                  required
                />
              </div>
            </div>

            <div className="auth-field">
              <label htmlFor="reset-confirm-pw" className="auth-field-label">
                Confirm New Password
              </label>
              <div className="auth-input-wrap">
                <span className="auth-input-icon" aria-hidden="true">
                  ✓
                </span>
                <input
                  id="reset-confirm-pw"
                  type="password"
                  className="auth-input"
                  placeholder="Confirm new password"
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                  required
                />
              </div>
            </div>

            <button
              type="submit"
              className="auth-submit-btn"
              disabled={loading}
            >
              {loading ? "Updating Password..." : "Update Password"}
            </button>
          </form>

          <p className="auth-footer-text">
            Need a new code? <Link to="/forgot-password">Request Reset</Link> ·{" "}
            <Link to="/login">Sign In</Link>
          </p>
        </section>
      </div>
    </main>
  );
}