import { Link } from "react-router-dom";
import "../index.css";

export default function TermsPage() {
  return (
    <main className="lp-page">
      <div className="lp-container page-container--narrow">
        <div className="lp-header">
          <div>
            <div className="lp-eyebrow">KenyaRentals • Legal</div>
            <h1 className="lp-title">Terms of Service</h1>
            <p className="lp-subtitle">
              Guidelines for landlords and renters using KenyaRentals across
              Kenya.
            </p>
          </div>

          <Link to="/register" className="lp-btn-outline">
            ← Back to Sign Up
          </Link>
        </div>

        <article className="ui-card" style={{ display: "grid", gap: "1.2rem" }}>
          <section>
            <h2>1. Account Responsibility</h2>
            <p style={{ margin: 0, color: "var(--text-secondary)" }}>
              By creating an account, you confirm that your name, email address,
              and phone number are accurate and belong to you. You are
              responsible for keeping your password confidential and for
              activity occurring under your account.
            </p>
          </section>

          <section>
            <h2>2. Property Listings & Accuracy</h2>
            <p style={{ margin: 0, color: "var(--text-secondary)" }}>
              Landlords and property managers agree to provide truthful rental
              details, accurate monthly rent and deposit figures in KES, genuine
              photos or walkthroughs, and prompt availability updates when a
              unit is taken. Misleading or fraudulent listings may be removed.
            </p>
          </section>

          <section>
            <h2>3. Viewings, Payments & Agreements</h2>
            <p style={{ margin: 0, color: "var(--text-secondary)" }}>
              KenyaRentals connects prospective tenants with property listers.
              Parties should verify unit condition, lease terms, and payment
              receipts directly before paying deposits or signing tenancy
              agreements.
            </p>
          </section>

          <section>
            <h2>4. Acceptable Use</h2>
            <p style={{ margin: 0, color: "var(--text-secondary)" }}>
              You agree not to scrape listings, upload harmful files, harass
              other users, or use the platform for unlawful activities. We may
              suspend accounts that violate these terms.
            </p>
          </section>
        </article>
      </div>
    </main>
  );
}