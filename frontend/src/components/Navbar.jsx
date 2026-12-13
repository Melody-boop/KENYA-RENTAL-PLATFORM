
import { useEffect, useRef, useState } from "react";
import { Link, useNavigate } from "react-router-dom";

export default function Navbar({ floating = false }) {
  const navigate = useNavigate();
  const [menuOpen, setMenuOpen] = useState(false);
  const navbarRef = useRef(null);

  const isAuthenticated = Boolean(
    sessionStorage.getItem("token") ||
    sessionStorage.getItem("auth_token") ||
    localStorage.getItem("token") ||
    localStorage.getItem("auth_token")
  );

  const closeMenu = () => setMenuOpen(false);

  useEffect(() => {
    const handleClickOutside = (event) => {
      if (
        navbarRef.current &&
        !navbarRef.current.contains(event.target)
      ) {
        closeMenu();
      }
    };

    const handleEscape = (event) => {
      if (event.key === "Escape") {
        closeMenu();
      }
    };

    document.addEventListener("mousedown", handleClickOutside);
    document.addEventListener("touchstart", handleClickOutside);
    document.addEventListener("keydown", handleEscape);

    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
      document.removeEventListener("touchstart", handleClickOutside);
      document.removeEventListener("keydown", handleEscape);
    };
  }, []);

  const handleLogout = () => {
    ["token", "auth_token", "access", "refresh", "user"].forEach((key) => {
      localStorage.removeItem(key);
      sessionStorage.removeItem(key);
    });

    closeMenu();
    navigate("/login");
  };

  return (
    <header
      ref={navbarRef}
      className={`kr-navbar ${floating ? "kr-navbar--floating" : ""}`}
    >
      <div className="kr-navbar-inner">
        <Link to="/listings" className="kr-brand" onClick={closeMenu}>
          <span className="kr-brand-icon" aria-hidden="true">
            <svg
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2.5"
              strokeLinecap="round"
              strokeLinejoin="round"
            >
              <rect x="5" y="3" width="14" height="18" rx="1" />
              <path d="M9 7h2v2H9zM13 7h2v2h-2zM9 12h2v2H9zM13 12h2v2h-2zM10 21v-4h4v4" />
            </svg>
          </span>
          <span>KenyaRentals</span>
        </Link>

        <button
          type="button"
          className={`kr-menu-toggle ${menuOpen ? "is-open" : ""}`}
          aria-label={menuOpen ? "Close navigation menu" : "Open navigation menu"}
          aria-expanded={menuOpen}
          aria-controls="kr-primary-navigation"
          onClick={() => setMenuOpen((previous) => !previous)}
        >
          <span></span>
          <span></span>
          <span></span>
        </button>

        <nav
          id="kr-primary-navigation"
          className={`kr-nav-links ${menuOpen ? "kr-nav-links--open" : ""}`}
          aria-label="Primary navigation"
        >
          <Link to="/listings" onClick={closeMenu}>
            Browse Properties
          </Link>

          <Link to="/#features" onClick={closeMenu}>
            Features
          </Link>

          <Link to="/#how-it-works" onClick={closeMenu}>
            How It Works
          </Link>

          <Link
            to={isAuthenticated ? "/dashboard" : "/login?next=/dashboard"}
            onClick={closeMenu}
          >
            Landlord Portal
          </Link>

          <Link
            to="/"
            className="kr-nav-cta"
            onClick={closeMenu}
          >
            List Your Property
          </Link>

          {isAuthenticated && (
            <button
              type="button"
              onClick={handleLogout}
              className="kr-nav-logout"
            >
              Log Out
            </button>
          )}
        </nav>
      </div>
    </header>
  );
}
