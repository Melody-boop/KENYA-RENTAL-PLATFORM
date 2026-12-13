
import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import api from "../api";
import { resolveMediaUrl } from "../utils/media";
import "../index.css";

const TYPE_LABELS = {
  SINGLE: "Single Room",
  BEDSITTER: "Bedsitter",
  "1BR": "1 Bedroom",
  "2BR": "2 Bedroom",
  "3BR": "3 Bedroom",
  "4BR_PLUS": "4+ Bedroom",
};

export default function ListingsPage() {
 const [listings, setListings] = useState([]);
 const [locations, setLocations] = useState({
  counties: [],
  towns: [],
  neighborhoods: [],
});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [searchTerm, setSearchTerm] = useState("");
  const [selectedType, setSelectedType] = useState("");
  const [selectedCounty, setSelectedCounty] = useState("");
  const [selectedTown, setSelectedTown] = useState("");
  const [selectedNeighborhood, setSelectedNeighborhood] = useState("");
  const [maxRent, setMaxRent] = useState("");

  useEffect(() => {
    let active = true;

    async function loadListings() {
      try {
        setLoading(true);
        setError("");

        const response = await api.get("/api/listings/", {
         params: {
          q: searchTerm.trim(),
          county: selectedCounty,
          town: selectedTown,
          neighborhood: selectedNeighborhood,
          housing_type: selectedType,
          max_rent: maxRent,
         },
        });
        console.log("LISTINGS API RESPONSE:", response.data);

        if (active) {
          setListings(Array.isArray(response.data) ? response.data : []);
        }
      } catch (err) {
        if (active) {
          setError(
            err.response?.data?.detail ||
              "Could not load properties. Please try again."
          );
        }
      } finally {
        if (active) setLoading(false);
      }
    }

    loadListings();

    return () => {
      active = false;
    };
  }, []);
    useEffect(() => {
    async function loadLocations() {
      try {
        const response = await api.get("/api/locations/");
        setLocations(response.data);
        console.log("LOCATIONS API RESPONSE:", response.data);
      } catch (err) {
        console.error("Failed to load locations:", err);
      }
    }

    loadLocations();
  }, []);

  // FILTER PROPERTIES
  const filteredListings = useMemo(() => {
    const query = searchTerm.trim().toLowerCase();

    return listings.filter((listing) => {
      const searchableText = [
        listing.title,
        listing.description,
        listing.neighborhood_name,
        listing.town_name,
        listing.county_name,
      ]
        .filter(Boolean)
        .join(" ")
        .toLowerCase();

      const matchesSearch = !query || searchableText.includes(query);

      const matchesType =
        !selectedType || listing.housing_type === selectedType;

      const matchesCounty =
        !selectedCounty || listing.county_name === selectedCounty;

      const matchesTown =
        !selectedTown || listing.town_name === selectedTown;

      const matchesNeighborhood =
        !selectedNeighborhood ||
        listing.neighborhood_name === selectedNeighborhood;

      const matchesRent =
        !maxRent || Number(listing.monthly_rent) <= Number(maxRent);

      return (
        matchesSearch &&
        matchesType &&
        matchesCounty &&
        matchesTown &&
        matchesNeighborhood &&
        matchesRent
      );
    });
  }, [
    listings,
    searchTerm,
    selectedType,
    selectedCounty,
    selectedTown,
    selectedNeighborhood,
    maxRent,
  ]);

  // FILTER DROPDOWN OPTIONS
    const counties = locations.counties;

  const towns = locations.towns.filter(
    (town) =>
      !selectedCounty || town.county_id === selectedCounty
  );

  const neighborhoods = locations.neighborhoods.filter(
    (neighborhood) =>
      !selectedTown || neighborhood.town_id === selectedTown
  );

  return (
    <main className="lp-page">

  {/* HERO SECTION */}
  <section className="lp-hero">
    <div className="lp-hero-inner">

      <div className="lp-hero-content">
        <span className="lp-hero-tag">
          YOUR NEXT HOME STARTS HERE
        </span>

        <h1>
          Find a place
          <br />
          <span>to call home.</span>
        </h1>

        <p>
          KenyaRentals makes finding your next rental home easier.
          Explore available houses across Kenya, discover properties
          in your preferred location and connect directly with landlords.
        </p>

        <div className="lp-hero-actions">
          <button
            type="button"
            onClick={() => {
              document.getElementById("available-properties")
                ?.scrollIntoView({ behavior: "smooth" });
            }}
          >
            Browse Properties
          </button>
        </div>

        <div className="lp-hero-trust">
          <span>✓ Explore available rental homes</span>
          <span>✓ Connect directly with landlords</span>
        </div>
      </div>
       <section
          className="lp-search-panel"
          aria-label="Search rental properties"
        >
          <div className="lp-search-heading">
            <h2>Find your next home</h2>
            <p>
              Choose your preferred location, property type and budget.
            </p>
          </div>

          <div className="lp-search-controls">
            <label className="lp-search-field">
  <span>County</span>
  <select
    value={selectedCounty}
    onChange={(e) => {
      setSelectedCounty(e.target.value);
      setSelectedTown("");
      setSelectedNeighborhood("");
    }}
  >
    <option value="">All counties</option>
    {counties.map((county) => (
      <option key={county.id} value={county.id}>
        {county.name}
      </option>
    ))}
  </select>
</label>

<label className="lp-search-field">
  <span>Town</span>
  <select
    value={selectedTown}
    onChange={(e) => {
      setSelectedTown(e.target.value);
      setSelectedNeighborhood("");
    }}
    disabled={!selectedCounty}
  >
    <option value="">All towns</option>
    {towns.map((town) => (
      <option key={town.id} value={town.id}>
        {town.name}
      </option>
    ))}
  </select>
</label>

<label className="lp-search-field">
  <span>Area / Neighborhood</span>
  <select
    value={selectedNeighborhood}
    onChange={(e) => setSelectedNeighborhood(e.target.value)}
    disabled={!selectedTown}
  >
    <option value="">All areas</option>
    {neighborhoods.map((area) => (
      <option key={area.id} value={area.id}>
        {area.name}
      </option>
    ))}
  </select>
</label>

            <label className="lp-search-field">
              <span>Property type</span>
              <select
                value={selectedType}
                onChange={(e) => setSelectedType(e.target.value)}
              >
                <option value="">All property types</option>
                {Object.entries(TYPE_LABELS).map(([value, label]) => (
                  <option key={value} value={value}>
                    {label}
                  </option>
                ))}
              </select>
            </label>

            <label className="lp-search-field">
              <span>Keyword</span>
              <input
                type="search"
                placeholder="e.g. bedsitter, spacious..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
              />
            </label>

            <label className="lp-search-field">
              <span>Maximum monthly rent (KSh)</span>
              <input
                type="number"
                min="0"
                placeholder="e.g. 15000"
                value={maxRent}
                onChange={(e) => setMaxRent(e.target.value)}
              />
            </label>
          </div>

          <div className="lp-quick-filters">
            <span>Quick filters:</span>

            <button
              type="button"
              onClick={() => setSelectedType("BEDSITTER")}
            >
              Bedsitter
            </button>

            <button
              type="button"
              onClick={() => setSelectedType("1BR")}
            >
              1 Bedroom
            </button>

            <button
              type="button"
              onClick={() => setSelectedType("2BR")}
            >
              2 Bedroom
            </button>
          </div>

          <button
            type="button"
            className="lp-search-button"
            onClick={() => {
              document
                .getElementById("available-properties")
                ?.scrollIntoView({ behavior: "smooth" });
            }}
          >
            Find Available Houses
          </button>
        </section>
    </div>
  </section>

  <div className="lp-container">

    {/* SEARCH PANEL */}

        {/* SEARCH PANEL */}
        

        {/* AVAILABLE PROPERTIES */}
        <section
          id="available-properties"
          className="lp-properties-section"
        >
          <div className="lp-section-heading">
            <div>
              <span className="lp-eyebrow">EXPLORE RENTALS</span>
              <h2>Available Properties</h2>
              <p>Discover spaces that match your needs.</p>
            </div>
          </div>

          {loading && (
            <div className="ui-card">
              Loading available properties...
            </div>
          )}

          {!loading && error && (
            <div className="alert-error">{error}</div>
          )}

          {!loading && !error && (
            <>
              <div className="lp-meta">
                <span>
                  {filteredListings.length}{" "}
                  {filteredListings.length === 1
                    ? "property"
                    : "properties"}{" "}
                  found
                </span>

                {(searchTerm ||
                  selectedType ||
                  selectedCounty ||
                  selectedTown ||
                  selectedNeighborhood ||
                  maxRent) && (
                  <button
                    type="button"
                    className="lp-clear-filters"
                    onClick={() => {
                      setSearchTerm("");
                      setSelectedType("");
                      setSelectedCounty("");
                      setSelectedTown("");
                      setSelectedNeighborhood("");
                      setMaxRent("");
                    }}
                  >
                    Clear filters
                  </button>
                )}
              </div>

              {filteredListings.length === 0 ? (
                <div className="ui-card lp-empty-state">
                  <h2>
                    {listings.length === 0
                      ? "No properties available yet"
                      : "No matching properties found"}
                  </h2>
                  <p>
                    {listings.length === 0
                      ? "New rental properties will appear here when published."
                      : "Try another location or property type."}
                  </p>
                </div>
              ) : (
                <div className="lp-grid">
                  {filteredListings.map((listing) => {
                    const imageUrl = resolveMediaUrl(listing.image);

                    const location = [
                      listing.neighborhood_name,
                      listing.town_name,
                      listing.county_name,
                    ]
                      .filter(Boolean)
                      .join(", ");

                    const typeLabel =
                      TYPE_LABELS[listing.housing_type] ||
                      listing.housing_type ||
                      "Rental Property";

                    return (
                      <article
                        className="lp-card"
                        key={listing.id}
                      >
                        <Link
                          to={`/listings/${listing.id}`}
                          aria-label={`View ${listing.title}`}
                        >
                          {imageUrl ? (
                            <img
                              src={imageUrl}
                              alt={listing.title}
                              className="lp-card-img"
                            />
                          ) : (
                            <div className="lp-card-placeholder">
                              No property photo
                            </div>
                          )}
                        </Link>

                        <div className="lp-card-body">
                          <div className="lp-card-badges">
                            <span className="badge">
                              {typeLabel}
                            </span>

                            {listing.is_verified && (
                              <span className="badge badge--success">
                                Verified
                              </span>
                            )}
                          </div>

                          <h2 className="lp-card-title">
                            <Link to={`/listings/${listing.id}`}>
                              {listing.title}
                            </Link>
                          </h2>

                          <div className="lp-card-location">
                            {location || "Kenya"}
                          </div>

                          <p className="lp-card-desc">
                            {listing.description ||
                              "No description provided."}
                          </p>

                          <div className="lp-card-footer">
                            <div className="lp-card-price">
                              KSh{" "}
                              {Number(
                                listing.monthly_rent
                              ).toLocaleString("en-KE")}
                              <span> / month</span>
                            </div>

                            <Link
                              to={`/listings/${listing.id}`}
                              className="btn btn-secondary"
                            >
                              View Details
                            </Link>
                          </div>
                        </div>
                      </article>
                    );
                  })}
                </div>
              )}
            </>
          )}
        </section>
      </div>
    </main>
  );
}
