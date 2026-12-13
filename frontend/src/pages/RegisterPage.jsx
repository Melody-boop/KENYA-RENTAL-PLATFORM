import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import api from "../api";
import "../index.css";

function normalizePhone(raw) {
  const digitsOnly = String(raw || "").replace(/[^\d]/g, "");
  if (digitsOnly.startsWith("0") && digitsOnly.length === 10) {
    return `254${digitsOnly.slice(1)}`;
  }
  return digitsOnly;
}

function extractErrorMessage(err) {
  if (!err?.response) {
    return "Unable to reach the server. Please check your connection and try again.";
  }

  const data = err.response.data;
  if (!data) {
    return "Could not create your account. Please try again.";
  }

  if (typeof data === "string") {
    if (data.trim().startsWith("<!DOCTYPE html>") || data.trim().startsWith("<html")) {
      return "Registration endpoint returned an HTML page instead of JSON. Please check your Django register view.";
    }
    return data;
  }

  if (data.detail) {
    return Array.isArray(data.detail) ? data.detail[0] : String(data.detail);
  }

  if (data.non_field_errors) {
    return Array.isArray(data.non_field_errors)
      ? data.non_field_errors[0]
      : String(data.non_field_errors);
  }

  if (typeof data === "object") {
    for (const [field, messages] of Object.entries(data)) {
      const msg = Array.isArray(messages) ? messages[0] : messages;
      if (typeof msg === "string" && msg.trim()) {
        const cleanField = field.replaceAll("_", " ");
        return msg.toLowerCase().includes(cleanField)
          ? msg
          : `${cleanField}: ${msg}`;
      }
    }
  }

  return "Could not create your account. Please review your details and try again.";
}

export default function RegisterPage() {
  const navigate = useNavigate();

  const [fullName, setFullName] = useState("");
  const [phone, setPhone] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [agreed, setAgreed] = useState(false);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");

    const nameClean = fullName.trim();
    const phoneClean = normalizePhone(phone);
    const emailClean = email.trim().toLowerCase();

    if (nameClean.length < 2) {
      setError("Please enter your full name.");
      return;
    }

    if (phoneClean.length < 9) {
      setError("Please enter a valid phone number (e.g. 2547XXXXXXXX).");
      return;
    }

    if (!emailClean || !emailClean.includes("@")) {
      setError("Please enter a valid email address.");
      return;
    }

    if (password.length < 6) {
      setError("Password must be at least 6 characters.");
      return;
    }

    if (password !== confirmPassword) {
      setError("Passwords do not match.");
      return;
    }

    if (!agreed) {
      setError("Please agree to the Terms and Privacy Policy to create an account.");
      return;
    }

    setLoading(true);
    try {
      const payload = {
        full_name: nameClean,
        name: nameClean,
        phone: phoneClean,
        phone_number: phoneClean,
        email: emailClean,
        username: emailClean,
        password,
        password_confirm: confirmPassword,
        role: "LANDLORD",
      };

      const res = await api.post("/api/auth/register/", payload);
      const data = res.data && typeof res.data === "object" ? res.data : {};

      const token =
        data.access || data.token || data.auth_token || data.key || "";

      const userRecord = data.user || {
        full_name: nameClean,
        phone: phoneClean,
        email: emailClean,
      };

      if (token) {
        localStorage.setItem("token", token);
        localStorage.setItem("auth_token", token);
        if (data.access) localStorage.setItem("access", data.access);
        if (data.refresh) localStorage.setItem("refresh", data.refresh);
        localStorage.setItem("user", JSON.stringify(userRecord));
        navigate("/dashboard");
      } else {
        navigate("/login", {
          state: {
            registeredEmail: emailClean,
            notice: "Account created! Sign in with your email and password.",
          },
        });
      }
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  const handleGoogleSignup = () => {
    const baseUrl = api.defaults?.baseURL || "http://127.0.0.1:8000";
    window.location.href = `${baseUrl.replace(/\/$/, "")}/accounts/`;
  };

  return (
    <main className="auth-page">
      <div className="auth-shell">
        <Link to="/listings" className="auth-brand">
          <span className="auth-brand-icon">KR</span>
          <span>KenyaRentals</span>
        </Link>

        <section className="auth-card" aria-labelledby="register-heading">
          <div className="auth-header">
            <h1 id="register-heading">Landlord Portal</h1>
            <p>Create your account to list vacant properties</p>
          </div>

          {error && (
            <div className="alert-error" role="alert">
              {error}
            </div>
          )}

          <form className="auth-form" onSubmit={handleSubmit} noValidate>
            <div className="auth-row-2">
              <div className="auth-field">
                <label htmlFor="reg-fullname" className="auth-field-label">
                  Full Name
                </label>
                <div className="auth-input-wrap">
                  <span className="auth-input-icon" aria-hidden="true">
                    @
                  </span>
                  <input
                    id="reg-fullname"
                    type="text"
                    className="auth-input"
                    placeholder="Full Name"
                    value={fullName}
                    onChange={(e) => {
                      setFullName(e.target.value);
                      if (error) setError("");
                    }}
                    autoComplete="name"
                    required
                  />
                </div>
              </div>

              <div className="auth-field">
                <label htmlFor="reg-phone" className="auth-field-label">
                  Phone Number
                </label>
                <div className="auth-input-wrap">
                  <span className="auth-input-icon" aria-hidden="true">
                    #
                  </span>
                  <input
                    id="reg-phone"
                    type="tel"
                    className="auth-input"
                    placeholder="2547XXXXXXXX"
                    value={phone}
                    onChange={(e) => {
                      setPhone(e.target.value);
                      if (error) setError("");
                    }}
                    autoComplete="tel"
                    required
                  />
                </div>
              </div>
            </div>

            <div className="auth-field">
              <label htmlFor="reg-email" className="auth-field-label">
                Email Address
              </label>
              <div className="auth-input-wrap">
                <span className="auth-input-icon" aria-hidden="true">
                  ✉
                </span>
                <input
                  id="reg-email"
                  type="email"
                  className="auth-input"
                  placeholder="Email Address"
                  value={email}
                  onChange={(e) => {
                    setEmail(e.target.value);
                    if (error) setError("");
                  }}
                  autoComplete="email"
                  required
                />
              </div>
            </div>

            <div className="auth-row-2">
              <div className="auth-field">
                <label htmlFor="reg-password" className="auth-field-label">
                  Password
                </label>
                <div className="auth-input-wrap">
                  <span className="auth-input-icon" aria-hidden="true">
                    *
                  </span>
                  <input
                    id="reg-password"
                    type="password"
                    className="auth-input"
                    placeholder="Password"
                    value={password}
                    onChange={(e) => {
                      setPassword(e.target.value);
                      if (error) setError("");
                    }}
                    autoComplete="new-password"
                    required
                  />
                </div>
              </div>

              <div className="auth-field">
                <label htmlFor="reg-confirm" className="auth-field-label">
                  Confirm Password
                </label>
                <div className="auth-input-wrap">
                  <span className="auth-input-icon" aria-hidden="true">
                    ✓
                  </span>
                  <input
                    id="reg-confirm"
                    type="password"
                    className="auth-input"
                    placeholder="Confirm Password"
                    value={confirmPassword}
                    onChange={(e) => {
                      setConfirmPassword(e.target.value);
                      if (error) setError("");
                    }}
                    autoComplete="new-password"
                    required
                  />
                </div>
              </div>
            </div>

            <label className="auth-check-label" style={{ marginTop: "0.1rem" }}>
              <input
                type="checkbox"
                checked={agreed}
                onChange={(e) => {
                  setAgreed(e.target.checked);
                  if (error) setError("");
                }}
              />
              <span>
                I agree to the <Link to="/terms">Terms</Link> and{" "}
                <Link to="/privacy">Privacy Policy</Link>.
              </span>
            </label>

            <button
              type="submit"
              className="auth-submit-btn"
              disabled={loading}
            >
              {loading ? "Creating Account..." : "Create Account"}
            </button>
          </form>

          <div className="auth-divider">OR</div>

          <button
            type="button"
            className="btn auth-google-btn"
            onClick={handleGoogleSignup}
          >
            <span className="auth-google-g">G</span>
            <span>Continue with Google</span>
          </button>

          <p className="auth-footer-text">
            Already have an account? <Link to="/login">Sign In</Link>
          </p>
        </section>
      </div>
    </main>
  );
}