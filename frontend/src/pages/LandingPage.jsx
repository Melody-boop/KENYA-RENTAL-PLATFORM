import { useState } from "react";
import { Link } from "react-router-dom";
import "../index.css";
export default function LandingPage() {
      const [menuOpen, setMenuOpen] = useState(false);
  return (
    <main className="lp-page">
      {/* NAVIGATION */}
      <header className="lp-navbar">
        <div className="lp-navbar-inner">

          <Link to="/" className="lp-logo">
            <span className="lp-logo-icon">⌂</span>
            <span>KenyaRentals</span>
          </Link>

          <button
            className={`lp-menu-toggle ${menuOpen ? "active" : ""}`}
            onClick={() => setMenuOpen(!menuOpen)}
            aria-label="Toggle navigation menu"
            aria-expanded={menuOpen}
          >
            <span></span>
            <span></span>
            <span></span>
          </button>

          <nav className={`lp-nav-links ${menuOpen ? "open" : ""}`}>
            <Link to="/listings" onClick={() => setMenuOpen(false)}>
              Browse Properties
            </Link>

            <a href="#features" onClick={() => setMenuOpen(false)}>
              Features
            </a>

            <a href="#how-it-works" onClick={() => setMenuOpen(false)}>
              How It Works
            </a>

            <Link to="/dashboard" onClick={() => setMenuOpen(false)}>
              Landlord Portal
            </Link>

            <Link
              to="/listings/new"
              className="lp-nav-cta"
              onClick={() => setMenuOpen(false)}
            >
              List Your Property
            </Link>
          </nav>

        </div>
      </header>

      {/* HERO SECTION */}
 <section
  className="lp-hero"
 style={{
  backgroundImage:
    "url('https://images.pexels.com/photos/27075286/pexels-photo-27075286/free-photo-of-modern-buildings-with-apartments.jpeg')",
}}
>
  
<div className="lp-hero-inner">

  <div className="lp-hero-content">
    <span className="lp-hero-tag">
      YOUR NEXT HOME STARTS HERE
    </span>

    <h1>
      Find a Home.
      <br />
      <span>Connect Directly.</span>
    </h1>

    <p>
      Discover rental houses and apartments across Kenya.
      Explore available properties and connect directly
      with landlords without unnecessary middlemen.
    </p>

    <div className="lp-hero-actions">
      <Link to="/listings" className="lp-primary-btn">
        Explore Properties →
      </Link>

      <Link to="/login?next=/listings/new" className="lp-secondary-btn">
        List Your Property
      </Link>
    </div>

    <div className="lp-hero-trust">
      <span>✓ Direct landlord contact</span>
      <span>✓ Simple property discovery</span>
    </div>
  </div>

  <div className="lp-search-panel">
    <span className="lp-eyebrow">KENYARENTALS</span>

    <h2>Looking for a place?</h2>

    <p>
      Your next home could be just a few clicks away.
      Start exploring rental homes across Kenya.
    </p>

    <div className="lp-search-feature">
      <div className="lp-feature-icon">⌖</div>
      <div>
        <strong>Explore locations</strong>
        <p>Browse homes in different Kenyan towns.</p>
      </div>
    </div>

    <div className="lp-search-feature">
      <div className="lp-feature-icon">✉</div>
      <div>
        <strong>Contact landlords</strong>
        <p>Discuss properties directly with landlords.</p>
      </div>
    </div>

    <Link to="/listings" className="lp-search-button">
      Find Your Next Home →
    </Link>

    <div className="lp-search-note">
      Find your next home with KenyaRentals.
    </div>
  </div>

</div>

</section>


      {/* FEATURES SECTION */}
      <section id="features" className="lp-features-section">
        <div className="lp-section-heading lp-centered-heading">
  

  <h2>      A Better Way to Find Your Next Home</h2>

  
</div>

        <div className="lp-feature-grid">
          <article className="lp-feature-card">
            <div className="lp-feature-icon">⌕</div>
            <h3>Easy Property Search</h3>
            <p>
              Explore rental homes across different locations and
              discover spaces that match your needs.
            </p>
          </article>

          <article className="lp-feature-card">
            <div className="lp-feature-icon">♧</div>
            <h3>Direct Landlord Connection</h3>
            <p>
              Connect with landlords directly and make enquiries
              without unnecessary middlemen.
            </p>
          </article>

          <article className="lp-feature-card">
            <div className="lp-feature-icon">⌂</div>
            <h3>Simple Property Listing</h3>
            <p>
              Landlords can showcase their rental properties and
              manage listings through a dedicated dashboard.
            </p>
          </article>
        </div>
      </section>

      {/* HOW IT WORKS */}
      <section id="how-it-works" className="lp-how-section">
        <div className="lp-section-heading lp-centered-heading">
          <div>
            <span className="lp-eyebrow">SIMPLE AND STRAIGHTFORWARD</span>
            <h2>How KenyaRentals Works</h2>
            <p>
              Whether you are looking for a home or listing one,
              getting started is simple.
            </p>
          </div>
        </div>

        <div className="lp-how-grid">
          <article className="lp-how-card">
            <span className="lp-how-label">FOR TENANTS</span>
            <h3>Find Your Next Home</h3>

            <div className="lp-how-step">
              <span>01</span>
              <div>
                <h4>Explore Properties</h4>
                <p>Browse available rental homes across Kenya.</p>
              </div>
            </div>

            <div className="lp-how-step">
              <span>02</span>
              <div>
                <h4>Compare Your Options</h4>
                <p>Review photos, locations, descriptions and rent.</p>
              </div>
            </div>

            <div className="lp-how-step">
              <span>03</span>
              <div>
                <h4>Contact the Landlord</h4>
                <p>Make an enquiry and arrange a property viewing.</p>
              </div>
            </div>

            <Link to="/listings" className="lp-how-link">
              Explore Properties →
            </Link>
          </article>

          <article className="lp-how-card">
            <span className="lp-how-label">FOR LANDLORDS</span>
            <h3>List Your Rental Property</h3>

            <div className="lp-how-step">
              <span>01</span>
              <div>
                <h4>Create an Account</h4>
                <p>Register and access your landlord dashboard.</p>
              </div>
            </div>

            <div className="lp-how-step">
              <span>02</span>
              <div>
                <h4>Add Your Property</h4>
                <p>Provide property details, rental information and photos.</p>
              </div>
            </div>

            <div className="lp-how-step">
              <span>03</span>
              <div>
                <h4>Publish Your Listing</h4>
                <p>Pay the one-time KSh 100 listing fee to publish.</p>
              </div>
            </div>

            <Link to="/listings/new" className="lp-how-link">
              List Your Property →
            </Link>
          </article>
        </div>
      </section>

      {/* CALL TO ACTION */}
      <section className="lp-bottom-cta">
        <div>
          <span className="lp-eyebrow">YOUR NEXT CHAPTER STARTS HERE</span>
          <h2>Ready to find your next home?</h2>
          <p>
            Explore available rental properties and connect directly
            with landlords.
          </p>
        </div>

        <Link to="/listings" className="lp-primary-btn">
          Explore Properties →
        </Link>
      </section>

      {/* FOOTER */}
      <footer className="lp-footer">
        <div className="lp-footer-inner">
          <div className="lp-footer-brand">
            <Link to="/" className="lp-footer-logo">
              <span className="lp-footer-logo-icon">⌂</span>
              KenyaRentals
            </Link>

            <p>
              Making it easier for tenants and landlords across Kenya
              to connect.
            </p>
          </div>

          <div className="lp-footer-column">
            <h3>Explore</h3>
            <Link to="/listings">Browse Properties</Link>
            <Link to="/#features">Features</Link>
            <Link to="/#how-it-works">How It Works</Link>
            <Link to="/login">Login</Link>
            <Link to="/register">Create an Account</Link>
          </div>

          <div className="lp-footer-column">
            <h3>For Landlords</h3>
            <Link to="/listings/new">List a Property</Link>
            <Link to="/dashboard">Landlord Dashboard</Link>
          </div>

          <div className="lp-footer-column">
            <h3>Legal</h3>
            <Link to="/terms">Terms and Conditions</Link>
            <Link to="/privacy">Privacy Policy</Link>
          </div>
        </div>

        <div className="lp-footer-bottom">
          <p>© {new Date().getFullYear()} KenyaRentals. All rights reserved.</p>
          <span>Connecting people with places to call home.</span>
        </div>
      </footer>

    </main>
  );
}
