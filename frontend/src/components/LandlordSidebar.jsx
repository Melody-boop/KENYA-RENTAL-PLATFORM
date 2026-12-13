import { Link } from "react-router-dom";
import "../styles/landlord-workspace.css";
import PropTypes from "prop-types";

function NavIcon({ name }) {
  const props = {
    width: 18,
    height: 18,
    viewBox: "0 0 24 24",
    fill: "none",
    stroke: "currentColor",
    strokeWidth: 2,
    strokeLinecap: "round",
    strokeLinejoin: "round",
    "aria-hidden": "true",
  };

  switch (name) {
    case "dashboard":
      return (
        <svg {...props} fill="currentColor" stroke="none">
          <rect x="3" y="3" width="8" height="10" rx="1.5" />
          <rect x="13" y="3" width="8" height="6" rx="1.5" />
          <rect x="13" y="11" width="8" height="10" rx="1.5" />
          <rect x="3" y="15" width="8" height="6" rx="1.5" />
        </svg>
      );
    case "properties":
      return (
        <svg {...props}>
          <path d="M3 10.5L12 3l9 7.5" />
          <path d="M5 9.5V20h14V9.5" />
        </svg>
      );
    case "add":
      return (
        <svg {...props}>
          <circle cx="12" cy="12" r="9" />
          <path d="M12 8v8M8 12h8" />
        </svg>
      );
    case "payments":
      return (
        <svg {...props}>
          <rect x="5" y="3" width="14" height="18" rx="2" />
          <path d="M9 8h6M9 12h6M9 16h4" />
        </svg>
      );
    case "profile":
      return (
        <svg {...props}>
          <circle cx="12" cy="8" r="4" />
          <path d="M4 20c0-3.5 3.6-6 8-6s8 2.5 8 6" />
        </svg>
      );
    case "settings":
      return (
        <svg {...props}>
          <circle cx="12" cy="12" r="3" />
          <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z" />
        </svg>
      );
    case "website":
      return (
        <svg {...props}>
          <circle cx="12" cy="12" r="9" />
          <path d="M3 12h18M12 3a14.5 14.5 0 0 1 0 18M12 3a14.5 14.5 0 0 0 0 18" />
        </svg>
      );
    case "logout":
      return (
        <svg {...props}>
          <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
          <path d="M16 17l5-5-5-5" />
          <path d="M21 12H9" />
        </svg>
      );
    default:
      return null;
  }
}

export default function LandlordSidebar({
  activeNav,
  onSelectNav,
  onScrollProperties,
  onLogout,
  isOpen = true,
  onClose,
  firstName = "John",
  phoneNumber = "",
  initials = "J",
}) 
{
  const closeOnMobile = () => {
    if (window.innerWidth <= 900 && onClose) {
      onClose();
    }
  };

  const handleNav = (fn) => {
    if (fn) fn();
    closeOnMobile();
  };

  return (
    <>
      {isOpen && (
        <div
          className="lw-backdrop"
          onClick={onClose}
          aria-hidden="true"
        />
      )}

      <aside className={`lw-sidebar ${isOpen ? "is-open" : "is-collapsed"}`}>
        <div>
          <div className="lw-sidebar-top">
            <Link
              to="/dashboard"
              className="lw-brand"
              onClick={closeOnMobile}
            >
              <span className="lw-brand-icon">
                <svg
                  width="18"
                  height="18"
                  viewBox="0 0 24 24"
                  fill="currentColor"
                  aria-hidden="true"
                >
                  <path d="M4 21V5a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v16H4zm4-13h2v2H8V8zm4 0h2v2h-2V8zm-4 4h2v2H8v-2zm4 0h2v2h-2v-2zm-4 4h2v2H8v-2zm4 0h2v2h-2v-2zm6-7h2a2 2 0 0 1 2 2v10h-4V9z" />
                </svg>
              </span>
              <span>KenyaRentals</span>
            </Link>

            {onClose && (
              <button
                type="button"
                className="lw-drawer-close"
                onClick={onClose}
                title="Hide sidebar"
                aria-label="Hide sidebar"
              >
                ✕
              </button>
            )}
          </div>

          <div className="lw-nav-group-label">WORKSPACE</div>
          <nav className="lw-nav-list">
            <button
              type="button"
              className={`lw-nav-item ${activeNav === "dashboard" ? "is-active" : ""}`}
              onClick={() => handleNav(() => onSelectNav("dashboard"))}
            >
              <span className="lw-nav-icon">
                <NavIcon name="dashboard" />
              </span>
              <span className="lw-nav-label">Dashboard</span>
            </button>

            <button
              type="button"
              className={`lw-nav-item ${activeNav === "properties" ? "is-active" : ""}`}
              onClick={() => handleNav(onScrollProperties)}
            >
              <span className="lw-nav-icon">
                <NavIcon name="properties" />
              </span>
              <span className="lw-nav-label">My Properties</span>
            </button>

            <Link
              to="/listings/new"
              className="lw-nav-item"
              onClick={closeOnMobile}
            >
              <span className="lw-nav-icon">
                <NavIcon name="add" />
              </span>
              <span className="lw-nav-label">Add Property</span>
            </Link>

            <button
              type="button"
              className={`lw-nav-item ${activeNav === "payments" ? "is-active" : ""}`}
              onClick={() => handleNav(() => onSelectNav("payments"))}
            >
              <span className="lw-nav-icon">
                <NavIcon name="payments" />
              </span>
              <span className="lw-nav-label">Listing Payments</span>
            </button>
          </nav>

          <div className="lw-nav-group-label">ACCOUNT</div>
          <nav className="lw-nav-list">
           <Link
  to="/profile"
  className="lw-nav-item"
  onClick={closeOnMobile}
>
  <span className="lw-nav-icon">
    <NavIcon name="profile" />
  </span>
  <span className="lw-nav-label">My Profile</span>
</Link>

            <button
              type="button"
              className={`lw-nav-item ${activeNav === "settings" ? "is-active" : ""}`}
              onClick={() => handleNav(() => onSelectNav("settings"))}
            >
              <span className="lw-nav-icon">
                <NavIcon name="settings" />
              </span>
              <span className="lw-nav-label">Settings</span>
            </button>

            <Link
              to="/listings"
              className="lw-nav-item"
              onClick={closeOnMobile}
            >
              <span className="lw-nav-icon">
                <NavIcon name="website" />
              </span>
              <span className="lw-nav-label">Visit Website</span>
            </Link>

            <button
              type="button"
              className="lw-nav-item"
              onClick={() => handleNav(onLogout)}
            >
              <span className="lw-nav-icon">
                <NavIcon name="logout" />
              </span>
              <span className="lw-nav-label">Logout</span>
            </button>
          </nav>
        </div>

        <div className="lw-sidebar-footer">
          <div className="lw-user-pill">
            <span className="lw-avatar">{initials[0] || "J"}</span>
            <div style={{ minWidth: 0 }}>
              <div style={{ fontSize: "0.9rem", fontWeight: 700, color: "#fff" }}>
                {firstName}
              </div>
              <div
                style={{
                  fontSize: "0.78rem",
                  color: "rgba(255, 255, 255, 0.65)",
                  overflow: "hidden",
                  textOverflow: "ellipsis",
                }}
              >
                {phoneNumber || "Landlord account"}
              </div>
            </div>
          </div>
        </div>
      </aside>
    </>
  );
}
NavIcon.propTypes = {
  name: PropTypes.string.isRequired,
};
LandlordSidebar.propTypes = {
  activeNav: PropTypes.string,
  onSelectNav: PropTypes.func,
  onScrollProperties: PropTypes.func,
  onLogout: PropTypes.func,
  isOpen: PropTypes.bool,
  onClose: PropTypes.func,
  firstName: PropTypes.string,
  phoneNumber: PropTypes.string,
  initials: PropTypes.string,
};