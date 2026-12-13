import { useEffect, useMemo, useState } from "react";
import { Link, useParams } from "react-router-dom";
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

const AVAILABILITY_LABELS = {
  NOW: "Available now",
  NEXT_MONTH: "Available next month",
  NEGOTIABLE: "Negotiable",
};

const FURNISHING_LABELS = {
  UNFURNISHED: "Unfurnished",
  SEMI_FURNISHED: "Semi-furnished",
  FURNISHED: "Furnished",
};

export default function ListingDetailPage() {
  const { id } = useParams();

  const [listing, setListing] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [activePhotoIndex, setActivePhotoIndex] = useState(0);

  useEffect(() => {
    if (!id) {
      setLoading(false);
      setError("Property ID is missing.");
      return;
    }

    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 12000);
    let active = true;

    async function loadListing() {
      setLoading(true);
      setError("");
      setActivePhotoIndex(0);
      try {
        const res = await api.get(`/api/listings/${id}/`, {
          signal: controller.signal,
          timeout: 12000,
        });
        if (!active) return;
        setListing(res.data);
      } catch (err) {
        if (!active) return;
        if (err.name === "CanceledError" || err.code === "ERR_CANCELED") {
          setError("Request timed out while loading property details.");
        } else {
          setError(
            err.response?.data?.detail || "Could not load property details."
          );
        }
      } finally {
        clearTimeout(timeoutId);
        if (active) setLoading(false);
      }
    }

    loadListing();
    return () => {
      active = false;
      clearTimeout(timeoutId);
      controller.abort();
    };
  }, [id]);

  const gallery = useMemo(() => {
    if (!listing) return [];
    const urls = [];
    const cover = resolveMediaUrl(listing.image);
    if (cover) urls.push(cover);

    const extraList =
      listing.gallery_images || listing.photos || listing.images || [];
    if (Array.isArray(extraList)) {
      extraList.forEach((entry) => {
        const raw =
          typeof entry === "string" ? entry : entry?.image || entry?.url;
        const resolved = resolveMediaUrl(raw);
        if (resolved && !urls.includes(resolved)) {
          urls.push(resolved);
        }
      });
    }
    return urls;
  }, [listing]);

  const amenitiesList = useMemo(() => {
    if (!listing?.amenities) return [];
    if (Array.isArray(listing.amenities)) {
      return listing.amenities.map((a) =>
        typeof a === "string" ? a.replaceAll("_", " ") : a?.name || String(a)
      );
    }
    if (typeof listing.amenities === "string") {
      try {
        const parsed = JSON.parse(listing.amenities);
        return Array.isArray(parsed)
          ? parsed.map((a) => String(a).replaceAll("_", " "))
          : [];
      } catch {
        return listing.amenities
          .split(",")
          .map((s) => s.trim())
          .filter(Boolean);
      }
    }
    return [];
  }, [listing]);

  if (loading) {
    return (
      <main className="ld-page">
        <div className="ld-container">
          <div className="ui-card">Loading property details...</div>
        </div>
      </main>
    );
  }

  if (error || !listing) {
    return (
      <main className="ld-page">
        <div className="ld-container">
          <div className="ld-topbar-actions">
            <Link to="/listings" className="btn btn-secondary">
              ← Back to Listings
            </Link>
          </div>
          <div className="alert-error">{error || "Property not found."}</div>
        </div>
      </main>
    );
  }

  const typeLabel =
    TYPE_LABELS[listing.housing_type] || listing.housing_type || "Rental";
  const locationText =
    [
      listing.neighborhood_name,
      listing.town_name,
      listing.county_name,
      listing.street_building,
    ]
      .filter(Boolean)
      .join(", ") || "Kenya";

  const videoUrl = resolveMediaUrl(listing.video_walkthrough || listing.video);
  const landlordName =
    listing.landlord_name ||
    listing.owner_name ||
    listing.landlord?.full_name ||
    listing.landlord?.username ||
    "Property Owner";
  const landlordPhone =
    listing.landlord_phone ||
    listing.contact_phone ||
    listing.phone_number ||
    listing.landlord?.phone_number ||
    "";

  return (
    <main className="ld-page">
      <div className="ld-container">
        <div className="ld-topbar-actions">
          <Link to="/listings" className="btn btn-secondary">
            ← Back to Listings
          </Link>

          <Link to="/listings/new" className="btn btn-primary">
            + Post a Property
          </Link>
        </div>

        <div className="ld-layout">
          <div className="ld-main-col">
            <section className="ui-card">
              {gallery.length > 0 ? (
                <>
                  <img
                    src={gallery[activePhotoIndex] || gallery[0]}
                    alt={listing.title}
                    className="ld-hero-img"
                  />
                  {gallery.length > 1 && (
                    <div className="ld-gallery-strip">
                      {gallery.map((url, idx) => (
                        <img
                          key={url + idx}
                          src={url}
                          alt={`${listing.title} view ${idx + 1}`}
                          className={`ld-thumb ${
                            idx === activePhotoIndex ? "ld-thumb--active" : ""
                          }`}
                          onClick={() => setActivePhotoIndex(idx)}
                        />
                      ))}
                    </div>
                  )}
                </>
              ) : (
                <div
                  className="lp-card-placeholder"
                  style={{ borderRadius: "12px" }}
                >
                  No photos uploaded for this property
                </div>
              )}

             <div className="ld-property-heading">
                <div className="lp-card-badges">
                  <span className="badge">{typeLabel}</span>
                  {listing.is_taken ? (
                    <span className="badge badge--warning">Marked Taken</span>
                  ) : listing.is_verified ? (
                    <span className="badge badge--success">Verified</span>
                  ) : null}
                </div>

                <h1 className="ld-title">{listing.title}</h1>
                <div className="ld-location">
                  {locationText}
                  {listing.landmark ? ` • Near ${listing.landmark}` : ""}
                </div>
              </div>
            </section>

            <section className="ui-card">
              <div className="lp-eyebrow">Overview</div>
              <h2>About this property</h2>
              <p
                style={{
                  margin: 0,
                  color: "var(--text-secondary)",
                  whiteSpace: "pre-line",
                }}
              >
                {listing.description || "No description provided."}
              </p>
            </section>

            <section className="ui-card">
              <div className="lp-eyebrow">Layout & Finishes</div>
              <h2>Property specifications</h2>
              <div className="ld-specs-grid">
                <div className="ld-spec-item">
                  <div className="ld-spec-label">Bedrooms</div>
                  <div className="ld-spec-val">{listing.bedrooms ?? "—"}</div>
                </div>
                <div className="ld-spec-item">
                  <div className="ld-spec-label">Bathrooms</div>
                  <div className="ld-spec-val">{listing.bathrooms ?? "—"}</div>
                </div>
                <div className="ld-spec-item">
                  <div className="ld-spec-label">Toilets</div>
                  <div className="ld-spec-val">{listing.toilets ?? "—"}</div>
                </div>
                <div className="ld-spec-item">
                  <div className="ld-spec-label">Furnishing</div>
                  <div className="ld-spec-val">
                    {FURNISHING_LABELS[listing.furnishing] ||
                      listing.furnishing ||
                      "Not specified"}
                  </div>
                </div>
              </div>
            </section>

            {amenitiesList.length > 0 && (
              <section className="ui-card">
                <div className="lp-eyebrow">Features</div>
                <h2>Amenities & utilities</h2>
                <div className="ld-amenities-list">
                  {amenitiesList.map((item) => (
                    <span key={item} className="badge">
                      {item}
                    </span>
                  ))}
                </div>
              </section>
            )}

            {videoUrl && (
              <section className="ui-card">
                <div className="lp-eyebrow">Media</div>
                <h2>Video walkthrough</h2>
                <video
                  src={videoUrl}
                  controls
                  style={{
                    width: "100%",
                    maxHeight: "380px",
                    borderRadius: "10px",
                    backgroundColor: "#0f172a",
                  }}
                />
              </section>
            )}
          </div>

          <aside className="ld-side-col">
            <div className="ui-card">
              <div className="ld-price-box">
                <div className="ld-price-label">Monthly Rent</div>
                <div className="ld-price-value">
                  KES {Number(listing.monthly_rent || 0).toLocaleString()}
                  <span> / month</span>
                </div>
              </div>

              <div className="ld-detail-rows">
                <div className="ld-detail-row">
                  <span>Property Type</span>
                  <span>{typeLabel}</span>
                </div>
                <div className="ld-detail-row">
                  <span>Availability</span>
                  <span>
                    {AVAILABILITY_LABELS[listing.availability] ||
                      listing.availability ||
                      "Available now"}
                  </span>
                </div>
                <div className="ld-detail-row">
                  <span>Security Deposit</span>
                  <span>
                    {listing.security_deposit != null &&
                    listing.security_deposit !== ""
                      ? `KES ${Number(listing.security_deposit).toLocaleString()}`
                      : "Not specified"}
                  </span>
                </div>
                <div className="ld-detail-row">
                  <span>Min. Lease</span>
                  <span>
                    {listing.min_rental_months
                      ? `${listing.min_rental_months} months`
                      : "Flexible / Not set"}
                  </span>
                </div>
                <div className="ld-detail-row">
                  <span>Landlord</span>
                  <span>{landlordName}</span>
                </div>
                {landlordPhone && (
                  <div className="ld-detail-row">
                    <span>Contact Phone</span>
                    <span>{landlordPhone}</span>
                  </div>
                )}
              </div>

              {landlordPhone ? (
                <a
                  href={`tel:${landlordPhone}`}
                  className="btn btn-primary"
                  style={{ width: "100%" }}
                >
                  Call {landlordPhone}
                </a>
              ) : (
                <Link
                  to="/listings"
                  className="btn btn-secondary"
                  style={{ width: "100%" }}
                >
                  Browse More Properties
                </Link>
              )}
            </div>
          </aside>
        </div>
      </div>
    </main>
  );
}