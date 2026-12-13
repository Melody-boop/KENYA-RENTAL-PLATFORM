import { useEffect, useMemo, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import api from "../api";
import { resolveMediaUrl } from "../utils/media";
import LandlordSidebar from "../components/LandlordSidebar";
import "../styles/landlord-workspace.css";

const TYPE_LABELS = {
  SINGLE: "Single Room",
  BEDSITTER: "Bedsitter",
  "1BR": "1 Bedroom",
  "2BR": "2 Bedroom",
  "3BR": "3 Bedroom",
  "4BR_PLUS": "4+ Bedroom",
};

function formatDateLabel(dateStr) {
  if (!dateStr) return "—";
  const d = new Date(dateStr);
  if (Number.isNaN(d.getTime())) return String(dateStr).slice(0, 10);
  return d.toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
  });
}

export default function DashboardPage() {
  const navigate = useNavigate();

  const [sidebarOpen, setSidebarOpen] = useState(() =>
    typeof window !== "undefined" ? window.innerWidth > 900 : true
  );
  const [activeNav, setActiveNav] = useState("dashboard");
  const [listings, setListings] = useState([]);
  const [dashboardCounts, setDashboardCounts] = useState({});
  const [dashboardUser, setDashboardUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // Filters
  const [searchText, setSearchText] = useState("");
  const [typeFilter, setTypeFilter] = useState("");
  const [pubFilter, setPubFilter] = useState("");
  const [availFilter, setAvailFilter] = useState("");
  const [sortOrder, setSortOrder] = useState("newest");

  // Applied filters
  const [appliedFilters, setAppliedFilters] = useState({
    q: "",
    type: "",
    pub: "",
    avail: "",
    sort: "newest",
  });

  const storedUser = useMemo(() => {
    try {
      return JSON.parse(localStorage.getItem("user") || "null");
    } catch {
      return null;
    }
  }, []);

  const displayName =
    [storedUser?.first_name, storedUser?.last_name].filter(Boolean).join(" ") ||
    storedUser?.username ||
    "John Kamau";
  const firstName =
    storedUser?.first_name || displayName.split(" ")[0] || "John";
  const initials =
    displayName
      .split(" ")
      .filter(Boolean)
      .slice(0, 2)
      .map((part) => part[0]?.toUpperCase())
      .join("") || "JK";

  const fetchListings = async () => {
  setLoading(true);
  setError("");

  try {
    const res = await api.get("/api/dashboard/");

    const rows = Array.isArray(res.data?.properties)
      ? res.data.properties
      : [];

    setListings(rows);
    setDashboardCounts(res.data?.counts || {});
    setDashboardUser(res.data?.user || null);
  } catch (err) {
    setError(
      err.response?.data?.detail ||
        "Could not load your dashboard. Please try again."
    );
  } finally {
    setLoading(false);
  }
};

  useEffect(() => {
    fetchListings();
  }, []);

  const handleApplyFilters = (e) => {
    e.preventDefault();
    setAppliedFilters({
      q: searchText.trim().toLowerCase(),
      type: typeFilter,
      pub: pubFilter,
      avail: availFilter,
      sort: sortOrder,
    });
  };

  const handleClearFilters = () => {
    setSearchText("");
    setTypeFilter("");
    setPubFilter("");
    setAvailFilter("");
    setSortOrder("newest");
    setAppliedFilters({
      q: "",
      type: "",
      pub: "",
      avail: "",
      sort: "newest",
    });
  };

  const handleDelete = async (id) => {
  const confirmed = window.confirm(
    "Are you sure you want to delete this property? This action cannot be undone."
  );

  if (!confirmed) return;

  setError("");

  try {
    await api.delete(`/api/listings/${id}/`);
    await fetchListings();
  } catch (err) {
    setError(
      err.response?.data?.detail ||
        "Could not delete this property. Please try again."
    );
  }
};

  const handleLogout = () => {
  localStorage.removeItem("token");
  localStorage.removeItem("auth_token");
  localStorage.removeItem("user");

  sessionStorage.removeItem("token");
  sessionStorage.removeItem("auth_token");
  sessionStorage.removeItem("user");

  navigate("/login");
};

  // KPI counts
 // KPI counts from the backend
const totalCount = dashboardCounts.total ?? listings.length;
const publishedCount = dashboardCounts.published ?? 0;
const unpublishedCount = dashboardCounts.unpublished ?? 0;
const unavailableCount = dashboardCounts.unavailable ?? 0;

  // Filtered + sorted rows
  const filteredListings = useMemo(() => {
    let rows = [...listings];

    if (appliedFilters.q) {
      rows = rows.filter((item) => {
        const haystack = [
          item.title,
          item.neighborhood_name,
          item.town_name,
          item.county_name,
          item.street_building,
        ]
          .filter(Boolean)
          .join(" ")
          .toLowerCase();
        return haystack.includes(appliedFilters.q);
      });
    }

    if (appliedFilters.type) {
      rows = rows.filter((item) => item.housing_type === appliedFilters.type);
    }

   if (appliedFilters.pub === "published") {
  rows = rows.filter(
    (item) => item.is_verified && item.is_published
  );
} else if (appliedFilters.pub === "unpublished") {
  rows = rows.filter(
    (item) => !item.is_verified || !item.is_published
  );
}

if (appliedFilters.avail === "available") {
  rows = rows.filter(
    (item) =>
      item.is_verified &&
      item.is_published &&
      !item.is_taken &&
      item.status === "ACTIVE"
  );
} else if (appliedFilters.avail === "taken") {
  rows = rows.filter(
    (item) => item.is_taken || item.status === "OCCUPIED"
  );
}

    rows.sort((a, b) => {
      const dateA = new Date(a.created_at || 0).getTime();
      const dateB = new Date(b.created_at || 0).getTime();
      if (appliedFilters.sort === "oldest") return dateA - dateB;
      if (appliedFilters.sort === "rent_high")
        return Number(b.monthly_rent || 0) - Number(a.monthly_rent || 0);
      if (appliedFilters.sort === "rent_low")
        return Number(a.monthly_rent || 0) - Number(b.monthly_rent || 0);
      return dateB - dateA;
    });

    return rows;
  }, [listings, appliedFilters]);

  const scrollToProperties = () => {
    setActiveNav("properties");
    const el = document.getElementById("my-properties-section");
    if (el) el.scrollIntoView({ behavior: "smooth" });
  };

  return (
    <div className="lw-shell">
      <LandlordSidebar
        activeNav={activeNav}
        onSelectNav={setActiveNav}
        onScrollProperties={scrollToProperties}
        onLogout={handleLogout}
        isOpen={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
        firstName={firstName}
        phoneNumber={dashboardUser?.phone_number || dashboardUser?.phone || ""}
        initials={initials}
      />

      <div className="lw-main-wrap">
        <header className="lw-topbar">
          <div className="lw-topbar-left">
            <button
              type="button"
              className="lw-menu-btn"
              onClick={() => setSidebarOpen((prev) => !prev)}
              title={sidebarOpen ? "Hide sidebar" : "Show sidebar"}
              aria-label={sidebarOpen ? "Hide sidebar" : "Show sidebar"}
            >
              ☰
            </button>

            <div className="lw-breadcrumb">
              Landlord workspace / <strong>Dashboard</strong>
            </div>
          </div>

          <div className="lw-topbar-user">
            <div>
              <div style={{ fontSize: "0.86rem", fontWeight: 700 }}>
                {displayName}
              </div>
              <div style={{ fontSize: "0.74rem", color: "var(--lw-muted)" }}>
                Landlord account
              </div>
            </div>
            <span className="lw-avatar lw-avatar--light">
              {initials[0] || "J"}
            </span>
          </div>
        </header>

        <main className="lw-content">
          <div className="lw-hero-row">
            <div>
              <div className="lw-eyebrow">Overview</div>
              <h1 className="lw-title">
  Welcome back{displayName ? `, ${firstName}` : ""}
</h1>
              <p className="lw-subtitle">
                Here&apos;s what&apos;s happening with your properties today.
              </p>
            </div>

            <Link to="/listings/new" className="lw-btn-primary">
              <span>+</span>
              <span>Add New Property</span>
            </Link>
          </div>

          {/* 4 KPI Cards */}
          <section className="lw-kpi-grid" aria-label="Property statistics">
            <div className="lw-kpi-card">
              <div className="lw-kpi-top">
                <span className="lw-kpi-label">Total Properties</span>
                <span className="lw-kpi-icon">🏢</span>
              </div>
              <div className="lw-kpi-value">{totalCount}</div>
              <div className="lw-kpi-sub">All listings in your account</div>
            </div>

            <div className="lw-kpi-card">
              <div className="lw-kpi-top">
                <span className="lw-kpi-label">Published Properties</span>
                <span
                  className="lw-kpi-icon"
                  style={{ backgroundColor: "#dcfce7", color: "#166534" }}
                >
                  ✓
                </span>
              </div>
              <div className="lw-kpi-value">{publishedCount}</div>
              <div className="lw-kpi-sub">Verified and available to renters</div>
            </div>

            <div className="lw-kpi-card">
              <div className="lw-kpi-top">
                <span className="lw-kpi-label">Unpublished Properties</span>
                <span
                  className="lw-kpi-icon"
                  style={{ backgroundColor: "#fef9c3", color: "#854d0e" }}
                >
                  ⏳
                </span>
              </div>
              <div className="lw-kpi-value">{unpublishedCount}</div>
              <div className="lw-kpi-sub">Awaiting verification</div>
            </div>

            <div className="lw-kpi-card">
              <div className="lw-kpi-top">
                <span className="lw-kpi-label">Unavailable Properties</span>
                <span className="lw-kpi-icon">🏡</span>
              </div>
              <div className="lw-kpi-value">{unavailableCount}</div>
              <div className="lw-kpi-sub">Marked as taken</div>
            </div>
          </section>

          {/* My Properties Section */}
          <section id="my-properties-section" className="lw-panel">
            <div className="lw-panel-header">
              <div>
                <h2 style={{ margin: 0, fontSize: "1.2rem", fontWeight: 700 }}>
                  My Properties
                </h2>
                <p
                  style={{
                    margin: "0.2rem 0 0",
                    fontSize: "0.84rem",
                    color: "var(--lw-muted)",
                  }}
                >
                  Manage availability, verification, and listing details.
                </p>
              </div>

              <Link to="/listings/new" className="lw-btn-outline-emerald">
                <span>+</span>
                <span>Add Property</span>
              </Link>
            </div>

            <form className="lw-filter-bar" onSubmit={handleApplyFilters}>
              <input
                type="text"
                className="lw-search-input"
                placeholder="Search title or location"
                value={searchText}
                onChange={(e) => setSearchText(e.target.value)}
              />

              <select
                value={typeFilter}
                onChange={(e) => setTypeFilter(e.target.value)}
              >
                <option value="">All property types</option>
                <option value="SINGLE">Single Room</option>
                <option value="BEDSITTER">Bedsitter</option>
                <option value="1BR">1 Bedroom</option>
                <option value="2BR">2 Bedroom</option>
                <option value="3BR">3 Bedroom</option>
                <option value="4BR_PLUS">4+ Bedroom</option>
              </select>

              <select
                value={pubFilter}
                onChange={(e) => setPubFilter(e.target.value)}
              >
                <option value="">All publication</option>
                <option value="published">Published</option>
                <option value="unpublished">Unpublished</option>
              </select>

              <select
                value={availFilter}
                onChange={(e) => setAvailFilter(e.target.value)}
              >
                <option value="">All availability</option>
                <option value="available">Available</option>
                <option value="taken">Taken</option>
              </select>

              <select
                value={sortOrder}
                onChange={(e) => setSortOrder(e.target.value)}
              >
                <option value="newest">Newest first</option>
                <option value="oldest">Oldest first</option>
                <option value="rent_high">Rent: High to low</option>
                <option value="rent_low">Rent: Low to high</option>
              </select>

              <button
                type="submit"
                className="lw-btn-primary"
                style={{ height: "36px", padding: "0 0.9rem" }}
              >
                Apply
              </button>

              <button
                type="button"
                className="lw-btn-ghost"
                style={{ height: "36px" }}
                onClick={handleClearFilters}
              >
                Clear
              </button>
            </form>

            {error && (
              <div style={{ padding: "0 1.35rem 1rem", color: "#991b1b" }}>
                {error}
              </div>
            )}

            <div className="lw-table-wrap">
              <table className="lw-table">
                <thead>
                  <tr>
                    <th>Property</th>
                    <th>Type</th>
                    <th>Rent</th>
                    <th>Publication</th>
                    <th>Availability</th>
                    <th>Listed</th>
                    <th style={{ textAlign: "right" }}>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {loading ? (
                    <tr>
                      <td
                        colSpan={7}
                        style={{ textAlign: "center", padding: "2rem" }}
                      >
                        Loading properties...
                      </td>
                    </tr>
                  ) : filteredListings.length === 0 ? (
                    <tr>
                      <td
                        colSpan={7}
                        style={{
                          textAlign: "center",
                          padding: "2rem",
                          color: "var(--lw-muted)",
                        }}
                      >
                        No properties match the current filter.
                      </td>
                    </tr>
                  ) : (
                    filteredListings.map((item) => {
                      const coverUrl =
                        resolveMediaUrl(item.image) ||
                        resolveMediaUrl(item.photos?.[0]?.image) ||
                        "";
                      const locText =
                        [
                          item.neighborhood_name,
                          item.town_name,
                          item.county_name,
                        ]
                          .filter(Boolean)
                          .join(", ") || "Kenya";
                      const typeLabel =
                        TYPE_LABELS[item.housing_type] ||
                        item.housing_type ||
                        "Property";

                      return (
                        <tr key={item.id}>
                          <td>
                            <div className="lw-prop-cell">
                              {coverUrl ? (
                                <img
                                  src={coverUrl}
                                  alt={item.title}
                                  className="lw-thumb"
                                />
                              ) : (
                                <div className="lw-thumb" />
                              )}
                              <div>
                                <div className="lw-prop-title">{item.title}</div>
                                <div className="lw-prop-loc">{locText}</div>
                              </div>
                            </div>
                          </td>

                          <td>
                            <span className="lw-type-pill">{typeLabel}</span>
                          </td>

                          <td>
                            <span className="lw-rent">
                              KSh{" "}
                              {Number(item.monthly_rent || 0).toLocaleString()}
                            </span>
                          </td>

  <td>
   {item.is_verified && item.is_published ? (
    <span className="lw-status-pill lw-status--published">
      Published
    </span>
  ) : (
    <span className="lw-status-pill lw-status--unpublished">
      Unpublished
    </span>
  )}
</td>

                         <td>
  {item.is_taken || item.status === "OCCUPIED" ? (
    <span className="lw-status-pill lw-status--pending">
      Taken
    </span>
  ) : item.is_verified &&
    item.is_published &&
    item.status === "ACTIVE" ? (
    <span className="lw-status-pill lw-status--published">
      Available
    </span>
  ) : (
    <span className="lw-status-pill lw-status--pending">
      Pending
    </span>
  )}
</td>

                          <td
                            style={{
                              color: "var(--lw-muted)",
                              whiteSpace: "nowrap",
                            }}
                          >
                            {formatDateLabel(item.created_at)}
                          </td>

          <td>
             <div className="lw-actions">
              <Link
                 to={`/listings/${item.id}`}
                 className="lw-icon-btn"
                 title="View listing"
             >
                👁
             </Link>
             <Link
                to={`/listings/${item.id}/edit`}
                className="lw-icon-btn"
                title="Edit listing"
             >
               ✏️
            </Link>

            <button
               type="button"
               className="lw-icon-btn lw-icon-btn--danger"
               title="Delete listing"
               onClick={() => handleDelete(item.id)}
             >
               🗑
            </button>
            </div>
               </td>
                        </tr>
                      );
                    })
                  )}
                </tbody>
              </table>
            </div>
          </section>
        </main>
      </div>
    </div>
  );
}