import { Link } from "react-router-dom";
import "../index.css";

export default function PrivacyPage() {
  return (
    <main className="lp-page">
      <div className="lp-container page-container--narrow">
        <div className="lp-header">
          <div>
            <div className="lp-eyebrow">KenyaRentals • Legal</div>
            <h1 className="lp-title">Privacy Policy</h1>
            <p className="lp-subtitle">
              How we collect, use, and protect your personal information.
            </p>
          </div>

          <Link to="/register" className="lp-btn-outline">
            ← Back to Sign Up
          </Link>
        </div>

        <article className="ui-card" style={{ display: "grid", gap: "1.2rem" }}>
          <section>
            <h2>1. Information We Collect</h2>
            <p style={{ margin: 0, color: "var(--text-secondary)" }}>
              When you register or manage listings, we collect account details
              such as your full name, email address, phone number, and any
              property details or media you choose to publish.
            </p>
          </section>

          <section>
            <h2>2. How We Use Your Information</h2>
            <p style={{ margin: 0, color: "var(--text-secondary)" }}>
              We use your information to authenticate your account, display
              active rental listings to prospective tenants, support listing or
              payment workflows, and maintain platform security.
            </p>
          </section>

          <section>
            <h2>3. Data Protection & Your Choices</h2>
            <p style={{ margin: 0, color: "var(--text-secondary)" }}>
              We apply reasonable technical safeguards to protect your account
              data and do not sell your personal contact details to third-party
              data brokers. You may update your profile details or request account
              assistance at any time.
            </p>
          </section>
        </article>
      </div>
    </main>
  );
}