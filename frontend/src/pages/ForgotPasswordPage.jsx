import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import api from "../api";
import "../index.css";

export default function ForgotPasswordPage() {
  const navigate = useNavigate();

  const [channel, setChannel] = useState("EMAIL"); // "EMAIL" | "PHONE"
  const [identifier, setIdentifier] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [info, setInfo] = useState("");
  const [resetToken, setResetToken] = useState("");
  const [debugCode, setDebugCode] = useState("");

  const handleRequestReset = async (e) => {
    e.preventDefault();
    setError("");
    setInfo("");
    setDebugCode("");

    const cleanValue = identifier.trim();
    if (!cleanValue) {
      setError(
        channel === "EMAIL"
          ? "Please enter your email address."
          : "Please enter your phone number (e.g. 2547XXXXXXXX)."
      );
      return;
    }

    setLoading(true);
    try {
      const res = await api.post("/api/auth/forgot-password/", {
        channel,
        identifier: cleanValue,
        email: channel === "EMAIL" ? cleanValue : undefined,
        phone: channel === "PHONE" ? cleanValue : undefined,
      });
      const data = res.data || {};
      setInfo(
        data.detail ||
          "If an account exists, a reset code or link has been sent."
      );
      if (data.token) setResetToken(data.token);
      if (data.debug_code) setDebugCode(data.debug_code);
    } catch (err) {
      const data = err.response?.data;
      setError(
        data?.detail ||
          data?.identifier?.[0] ||
          "Could not send reset instructions. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  const goToResetStep = () => {
    navigate("/reset-password", {
      state: {
        channel,
        identifier: identifier.trim(),
        token: resetToken,
      },
    });
  };

  return (
    <main className="auth-page">
      <div className="auth-shell">
        <Link to="/listings" className="auth-brand">
          <span className="auth-brand-icon">KR</span>
          <span>KenyaRentals</span>
        </Link>

        <section className="auth-card" aria-labelledby="forgot-heading">
          <div className="auth-header">
            <h1 id="forgot-heading">Forgot Password</h1>
            <p>Receive a reset link or code via email or phone</p>
          </div>

          {error && (
            <div className="alert-error" role="alert">
              {error}
            </div>
          )}

          {info && (
            <div
              className="ui-card"
              style={{
                backgroundColor: "#ecfdf5",
                borderColor: "#a7f3d0",
                color: "#065f46",
                marginBottom: "1rem",
                padding: "0.85rem 1rem",
                fontSize: "0.88rem",
              }}
            >
              <div>{info}</div>
              {debugCode && (
                <div style={{ marginTop: "0.4rem", fontWeight: 700 }}>
                  Dev Code: {debugCode}
                </div>
              )}
              <button
                type="button"
                onClick={goToResetStep}
                className="btn btn-primary"
                style={{ marginTop: "0.65rem", width: "100%" }}
              >
                Enter Code &amp; New Password →
              </button>
            </div>
          )}

          <div
            style={{
              display: "grid",
              gridTemplateColumns: "1fr 1fr",
              gap: "0.5rem",
              marginBottom: "1rem",
            }}
          >
            <button
              type="button"
              className={`btn ${channel === "EMAIL" ? "btn-primary" : "btn-secondary"}`}
              onClick={() => {
                setChannel("EMAIL");
                setError("");
                setInfo("");
              }}
            >
              Via Email
            </button>
            <button
              type="button"
              className={`btn ${channel === "PHONE" ? "btn-primary" : "btn-secondary"}`}
              onClick={() => {
                setChannel("PHONE");
                setError("");
                setInfo("");
              }}
            >
              Via Phone (SMS)
            </button>
          </div>

          <form className="auth-form" onSubmit={handleRequestReset} noValidate>
            <div className="auth-field">
              <label htmlFor="forgot-identifier" className="auth-field-label">
                {channel === "EMAIL" ? "Email Address" : "Phone Number"}
              </label>
              <div className="auth-input-wrap">
                <span className="auth-input-icon" aria-hidden="true">
                  {channel === "EMAIL" ? "✉" : "#"}
                </span>
                <input
                  id="forgot-identifier"
                  type={channel === "EMAIL" ? "email" : "tel"}
                  className="auth-input"
                  placeholder={
                    channel === "EMAIL"
                      ? "landlord@example.com"
                      : "2547XXXXXXXX"
                  }
                  value={identifier}
                  onChange={(e) => {
                    setIdentifier(e.target.value);
                    if (error) setError("");
                  }}
                  required
                />
              </div>
            </div>

            <button
              type="submit"
              className="auth-submit-btn"
              disabled={loading}
            >
              {loading
                ? "Sending..."
                : channel === "EMAIL"
                ? "Send Reset Link & Code"
                : "Send Reset Code"}
            </button>
          </form>

          <p className="auth-footer-text">
            Already have a code?{" "}
            <Link to="/reset-password">Reset Password</Link> ·{" "}
            <Link to="/login">Back to Sign In</Link>
          </p>
        </section>
      </div>
    </main>
  );
}