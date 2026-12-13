import { useEffect, useMemo, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import api from "../api";
import LandlordSidebar from "../components/LandlordSidebar";
import FormSectionCard from "../components/FormSectionCard";
import LocationCascadeFields from "../components/LocationCascadeFields";
import PropertySpecsFields from "../components/PropertySpecsFields";
import AmenitiesChecklist from "../components/AmenitiesChecklist";
import RentalConditionsFields from "../components/RentalConditionsFields";
import MediaUploadFields from "../components/MediaUploadFields";
import "../styles/landlord-workspace.css";

const HOUSING_TYPE_OPTIONS = [
  { value: "", label: "---------" },
  { value: "SINGLE", label: "Single room" },
  { value: "BEDSITTER", label: "Bedsitter" },
  { value: "1BR", label: "1 bedroom" },
  { value: "2BR", label: "2 bedroom" },
  { value: "3BR", label: "3 bedroom" },
  { value: "4BR_PLUS", label: "4+ bedroom" },
];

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

export default function CreateListingPage() {
  const navigate = useNavigate();
  const { id } = useParams();
  const isEditMode = Boolean(id);
  const [sidebarOpen, setSidebarOpen] = useState(() =>
    typeof window !== "undefined" ? window.innerWidth > 900 : true
  );
  const [activeNav, setActiveNav] = useState("add");

  // Location lookup data
  const [counties, setCounties] = useState([]);
  const [towns, setTowns] = useState([]);
  const [neighborhoods, setNeighborhoods] = useState([]);
  const [locationsLoaded, setLocationsLoaded] = useState(false);

  // Step 01: Basic information
  const [title, setTitle] = useState("");
  const [housingType, setHousingType] = useState("");
  const [monthlyRent, setMonthlyRent] = useState("");
  const [description, setDescription] = useState("");
  const [contactPhone, setContactPhone] = useState("");
  const [whatsappPhone, setWhatsappPhone] = useState("");
   <div
  style={{
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
    gap: "0.9rem",
  }}
>
  <label>
    <span>Contact phone number *</span>
    <input
      type="tel"
      required
      maxLength={15}
      placeholder="e.g. 0712345678"
      value={contactPhone}
      onChange={(e) => {
        setContactPhone(e.target.value);
        console.log("Phone input changed:", e.target.value);
}}
    
    />
  </label>

  <label>
    <span>WhatsApp phone number *</span>
    <input
      type="tel"
      required
      maxLength={15}
      placeholder="e.g. 0712345678"
      value={whatsappPhone}
      onChange={(e) => setWhatsappPhone(e.target.value)}
    />
  </label>
</div>
  // Step 02: Location details
  const [countyId, setCountyId] = useState("");
  const [townId, setTownId] = useState("");
  const [neighborhoodId, setNeighborhoodId] = useState("");
  const [streetBuilding, setStreetBuilding] = useState("");
  const [landmark, setLandmark] = useState("");

  // Step 03: Property specifications
  const [specs, setSpecs] = useState({
    bedrooms: "",
    bathrooms: "",
    toilets: "",
    furnishing: "",
  });

  // Step 04: Amenities & features
  const [amenities, setAmenities] = useState([]);

  // Step 05: Rental conditions
  const [conditions, setConditions] = useState({
    securityDeposit: "",
    availability: "NOW",
    minRentalMonths: "",
  });

  // Step 06: Photos & video walkthrough
  const [coverPhoto, setCoverPhoto] = useState(null);
  const [additionalPhotos, setAdditionalPhotos] = useState([]);
  const [videoWalkthrough, setVideoWalkthrough] = useState(null);

  // Review modal & submission state
  const [reviewOpen, setReviewOpen] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [successMsg, setSuccessMsg] = useState("");
  const [createdListingId, setCreatedListingId] = useState(null);
  const [phoneNumber, setPhoneNumber] = useState("");
  const [paymentStatus, setPaymentStatus] = useState("");
  const [paymentMessage, setPaymentMessage] = useState("");
  const [paymentOpen, setPaymentOpen] = useState(false);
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
    "";
  const firstName =
    storedUser?.first_name || displayName.split(" ")[0] || "John";
  const initials =
    displayName
      .split(" ")
      .filter(Boolean)
      .slice(0, 2)
      .map((part) => part[0]?.toUpperCase())
      .join("") || "JK";

  const coverPreviewUrl = useMemo(() => {
    if (!coverPhoto) return "";
    return URL.createObjectURL(coverPhoto);
  }, [coverPhoto]);

  useEffect(() => {
    return () => {
      if (coverPreviewUrl) URL.revokeObjectURL(coverPreviewUrl);
    };
  }, [coverPreviewUrl]);

 useEffect(() => {
  let active = true;

  async function loadLocations() {
    try {
      const response = await api.get("/api/locations/");

      if (!active) return;
        
      setCounties(response.data?.counties || []);
      setTowns(response.data?.towns || []);
      setNeighborhoods(response.data?.neighborhoods || []);
    } catch (error) {
      console.error("Failed to load location data:", error);
    } finally {
      if(active)
        setLocationsLoaded(true);
    }

  }

  loadLocations();

  return () => {
    active = false;
  };
}, []);
useEffect(() => {
  if (!isEditMode || !locationsLoaded) return;

  async function loadListing() {
    try {
      const response = await api.get(`/api/listings/${id}/`);
      const listing = response.data;

      console.log(
        "Listing loaded for editing:",
         JSON.stringify(listing, null, 2)
       );
       // Basic information
setTitle(listing.title || "");
setHousingType(listing.housing_type || "");
setMonthlyRent(listing.monthly_rent || "");
setDescription(listing.description || "");
setContactPhone(listing.contact_phone || "");
setWhatsappPhone(listing.whatsapp_phone || "");

// Property specifications
setSpecs({
  bedrooms: listing.bedrooms ?? "",
  bathrooms: listing.bathrooms ?? "",
  toilets: listing.toilets ?? "",
  furnishing: listing.furnishing_status || "",
});

// Amenities
setAmenities(
  Array.isArray(listing.amenities) ? listing.amenities : []
);

// Rental conditions
setConditions((prev) => ({
  ...prev,
  securityDeposit: listing.security_deposit ?? "",
  availability: listing.availability_option || "NOW",
  minRentalMonths: listing.minimum_rental_months ?? "",
}));

// Location
const selectedTown = towns.find(
  (town) => String(town.id) === String(listing.town)
);

setCountyId(selectedTown?.county_id || "");
setTownId(listing.town || "");
setNeighborhoodId(listing.neighborhood || "");

// Keep the existing listing ID for payment retries
setCreatedListingId(listing.id);

    } catch (error) {
      console.error("Failed to load listing:", error);
      setError("Could not load this property for editing.");
    }
  }

  loadListing();
}, [id, isEditMode, locationsLoaded]);

  const selectedLocationSummary = useMemo(() => {
    const nName = neighborhoods.find(
      (n) => String(n.id) === String(neighborhoodId)
    )?.name;
    const tName = towns.find((t) => String(t.id) === String(townId))?.name;
    const cName = counties.find((c) => String(c.id) === String(countyId))?.name;
    const parts = [nName, tName, cName, streetBuilding.trim()].filter(Boolean);
    return parts.length > 0 ? parts.join(", ") : "Not specified";
  }, [counties, towns, neighborhoods, countyId, townId, neighborhoodId, streetBuilding]);

  const housingTypeLabel =
    HOUSING_TYPE_OPTIONS.find((opt) => opt.value === housingType)?.label ||
    housingType ||
    "—";

  const handleLogout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("auth_token");
    localStorage.removeItem("user");
    navigate("/login");
  };

  const handleOpenReview = (e) => {
    e.preventDefault();
    setError("");
    if (!title.trim() || !housingType || !monthlyRent || !description.trim()) {
      setError("Please complete all required fields (*) before reviewing.");
      return;
    }
    setReviewOpen(true);
  };
const handlePublishProperty = async () => {

  // If a new listing was already saved, don't create another one.
  // Open payment so the landlord can complete the listing fee.
  if (createdListingId && !isEditMode) {
    setReviewOpen(false);
    setPaymentOpen(true);
    setPaymentMessage(
      "Your property is already saved. Complete the KSh 100 listing fee to publish it."
    );
    return;
  }

  setError("");
  setSuccessMsg("");
  setSubmitting(true);

  try {
    const formData = new FormData();

    formData.append("title", title.trim());
    formData.append("housing_type", housingType);
    formData.append("monthly_rent", monthlyRent);
    formData.append("description", description.trim());
    formData.append("contact_phone", contactPhone.trim());
    formData.append("whatsapp_phone", whatsappPhone.trim());

    if (townId) formData.append("town", townId);
    if (neighborhoodId) formData.append("neighborhood", neighborhoodId);

    if (streetBuilding.trim()) {
      formData.append("street_building", streetBuilding.trim());
    }

    if (landmark.trim()) {
      formData.append("nearby_landmark", landmark.trim());
    }

    if (specs.bedrooms !== "") {
      formData.append("bedrooms", specs.bedrooms);
    }

    if (specs.bathrooms !== "") {
      formData.append("bathrooms", specs.bathrooms);
    }

    if (specs.toilets !== "") {
      formData.append("toilets", specs.toilets);
    }

    if (specs.furnishing) {
      formData.append("furnishing_status", specs.furnishing);
    }

    if (amenities.length > 0) {
      formData.append("amenities", JSON.stringify(amenities));
    }

    if (conditions.securityDeposit !== "") {
      formData.append("security_deposit", conditions.securityDeposit);
    }

    if (conditions.availability) {
      formData.append("availability_option", conditions.availability);
    }

    if (conditions.minRentalMonths !== "") {
      formData.append("minimum_rental_months", conditions.minRentalMonths);
    }

  // Media files are uploaded separately after the listing is created.
const res = isEditMode
  ? await api.patch(`/api/listings/${id}/`, formData)
  : await api.post("/api/listings/", formData);

const createdId = res.data?.id || id;

if (!createdId) {
  throw new Error("Listing was created, but no listing ID was returned.");
}
const photosFormData = new FormData();

if (coverPhoto) {
  photosFormData.append("cover", coverPhoto);
}

additionalPhotos.forEach((file) => {
  photosFormData.append("photos", file);
});

if (videoWalkthrough) {
  photosFormData.append("video", videoWalkthrough);
}

if (photosFormData.has("cover") ||
    photosFormData.has("photos") ||
    photosFormData.has("video")) {
  await api.post(
    `/api/listings/${createdId}/photos/`,
    photosFormData
  );
}
setCreatedListingId(createdId);
setReviewOpen(false);

if (isEditMode) {
  setSuccessMsg("Property updated successfully.");
  setPaymentOpen(false);
} else {
  setPaymentOpen(true);
  setPaymentStatus("awaiting_phone");
  setPaymentMessage(
    "Your property has been saved. Complete the KSh 100 listing fee to publish it."
  );
}
    } catch (err) {
      setReviewOpen(false);
      
      const data = err.response?.data;
      if (typeof data === "string") {
        setError(data);
      } else if (data?.detail) {
        setError(data.detail);
      } else if (data && typeof data === "object") {
        const firstMsg = Object.entries(data)
          .map(
            ([field, msgs]) =>
              `${field}: ${Array.isArray(msgs) ? msgs.join(", ") : msgs}`
          )
          .join(" | ");
        setError(firstMsg || "Could not create listing. Check your inputs.");
      } else {
        setError("Could not create listing. Please try again.");
      }
    } finally {
      setSubmitting(false);
    }
  };
  const handleStartPayment = async (listingId = createdListingId) => {
  if (!listingId) {
    setPaymentMessage("No saved listing was found. Please try again.");
    return;
  }

  if (!phoneNumber.trim()) {
    setPaymentMessage("Please enter your M-Pesa phone number.");
    return;
  }

  setError("");
  setSubmitting(true);
  setPaymentStatus("pending");
  setPaymentMessage("Sending your M-Pesa payment request...");

  try {
   const response = await api.post(
  `/api/listings/${listingId}/mpesa/stk-push/`,
  { phone_number: phoneNumber.trim() }
 );

    const transactionId = response.data?.transaction?.id;

    if (!transactionId) {
      throw new Error("M-Pesa did not return a transaction ID.");
    }

    setPaymentMessage(
      "STK Push sent. Check your phone and enter your M-Pesa PIN."
    );

    for (let attempt = 0; attempt < 30; attempt++) {
      await new Promise((resolve) => setTimeout(resolve, 3000));

      const statusResponse = await api.get(
        `/api/mpesa/transactions/${transactionId}/`
      );

      const status = statusResponse.data?.status;
      setPaymentStatus(status);

      if (status === "completed") {
        setPaymentMessage("Payment successful! Your property is now published.");
        setPaymentOpen(false);
        setSuccessMsg("Property published successfully.");

        setTimeout(() => {
          navigate(`/listings/${listingId}`);
        }, 1000);

        return;
      }

      if (["cancelled", "timeout", "failed"].includes(status)) {
        setPaymentMessage(
          status === "cancelled"
            ? "Payment was cancelled. You can try again."
            : status === "timeout"
              ? "The payment request expired. You can try again."
              : "Payment failed. Please try again."
        );
        return;
      }
    }

    setPaymentMessage(
      "Payment is still pending. Check your phone and wait for confirmation."
    );
  } catch (err) {
    setPaymentMessage(
      err.response?.data?.detail ||
        err.message ||
        "Could not process payment. Please try again."
    );
  } finally {
    setSubmitting(false);
  }
};

  return (
    <div className="lw-shell">
      <LandlordSidebar
        activeNav={activeNav}
        onSelectNav={(key) => {
          setActiveNav(key);
          if (key === "dashboard" || key === "properties") {
            navigate("/dashboard");
          }
        }}
        onScrollProperties={() => navigate("/dashboard")}
        onLogout={handleLogout}
        isOpen={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
        firstName={firstName}
        phoneNumber={storedUser?.phone_number || "254712345678"}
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
              <Link to="/dashboard">Dashboard</Link>
              <span>/</span>
              <strong>Add Property</strong>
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

        <main className="lw-content" style={{ maxWidth: "980px" }}>
          <div className="lw-hero-row">
            <div>
              <div className="lw-eyebrow">New property</div>
              <h1 className="lw-title">Add a property</h1>
              <p className="lw-subtitle">
                Share useful details so tenants can understand the home before
                getting in touch.
              </p>
            </div>

            <div className="lw-hero-actions">
              <Link to="/listings" className="lw-btn-ghost">
                Browse Listings
              </Link>
              <Link to="/dashboard" className="lw-btn-ghost">
                Cancel
              </Link>
            </div>
          </div>

          {error && (
            <div
              className="lw-panel"
              style={{
                padding: "0.9rem 1.15rem",
                borderColor: "#fecaca",
                backgroundColor: "#fef2f2",
                color: "#991b1b",
                fontSize: "0.9rem",
                fontWeight: 500,
              }}
            >
              {error}
            </div>
          )}

          {successMsg && (
            <div
              className="lw-panel"
              style={{
                padding: "0.9rem 1.15rem",
                borderColor: "#86efac",
                backgroundColor: "#ecfdf5",
                color: "#166534",
                fontSize: "0.9rem",
                fontWeight: 600,
              }}
            >
              {successMsg}
            </div>
          )}

          <form
            onSubmit={handleOpenReview}
            style={{ display: "grid", gap: "1.15rem" }}
          >
            {/* 01 Basic Information */}
            <FormSectionCard
              step="01"
              title="Basic information"
              subtitle="Give the listing a clear title and describe the home."
            >
              <label>
                <span>Property title *</span>
                <input
                  type="text"
                  required
                  placeholder="e.g. Bright two-bedroom apartment near Westlands"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                />
              </label>

              <div
                style={{
                  display: "grid",
                  gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
                  gap: "0.9rem",
                }}
              >
                <label>
                  <span>Property type *</span>
                  <select
                    required
                    value={housingType}
                    onChange={(e) => setHousingType(e.target.value)}
                  >
                    {HOUSING_TYPE_OPTIONS.map((opt) => (
                      <option key={opt.value} value={opt.value}>
                        {opt.label}
                      </option>
                    ))}
                  </select>
                </label>

                <label>
                  <span>Monthly rent (KSh) *</span>
                  <div className="lw-prefix-group">
                    <span className="lw-prefix-tag">KES</span>
                    <input
                      type="number"
                      min="1"
                      step="1"
                      required
                      placeholder="e.g. 25000"
                      value={monthlyRent}
                      onChange={(e) => setMonthlyRent(e.target.value)}
                    />
                  </div>
                </label>
              </div>

              <label>
                <span>Detailed property description *</span>
                <span
                  style={{
                    fontSize: "0.8rem",
                    color: "var(--lw-muted)",
                    fontWeight: 400,
                  }}
                >
                  Describe the rooms, natural light, finishes, access, and what
                  makes this home a good fit.
                </span>
                <textarea
                  required
                  placeholder="Describe layout, finishes, natural light, access, and other useful details."
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                />
              </label>
            </FormSectionCard>

            {/* 02 Location Details */}
            <FormSectionCard
              step="02"
              title="Location details"
              subtitle="Help tenants find the property by county, town, neighborhood, and nearby landmarks."
            >
              <div
                style={{
                  display: "grid",
                  gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))",
                  gap: "0.9rem",
                }}
              >
                <LocationCascadeFields
                  counties={counties}
                  towns={towns}
                  neighborhoods={neighborhoods}
                  countyId={countyId}
                  townId={townId}
                  neighborhoodId={neighborhoodId}
                  onCountyChange={setCountyId}
                  onTownChange={setTownId}
                  onNeighborhoodChange={setNeighborhoodId}
                />
              </div>

              <div
                style={{
                  display: "grid",
                  gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
                  gap: "0.9rem",
                }}
              >
                <label>
                  <span>Street / apartment / court name (optional)</span>
                  <input
                    type="text"
                    placeholder="e.g. Kilimani Road, Greenview Court"
                    value={streetBuilding}
                    onChange={(e) => setStreetBuilding(e.target.value)}
                  />
                </label>

                <label>
                  <span>Nearby landmark (optional)</span>
                  <input
                    type="text"
                    placeholder="e.g. Near Yaya Centre or bus stage"
                    value={landmark}
                    onChange={(e) => setLandmark(e.target.value)}
                  />
                </label>
              </div>
            </FormSectionCard>

            {/* 03 Property Specifications */}
            <FormSectionCard
              step="03"
              title="Property specifications"
              subtitle="Add room counts and furnishing status where applicable."
            >
              <PropertySpecsFields specs={specs} onChange={setSpecs} />
            </FormSectionCard>

            {/* 04 Amenities & Features */}
            <FormSectionCard
              step="04"
              title="Amenities & features"
              subtitle="Select utilities, security, and compound features available with the property."
            >
              <AmenitiesChecklist selected={amenities} onChange={setAmenities} />
            </FormSectionCard>

            {/* 05 Rental Conditions */}
            <FormSectionCard
              step="05"
              title="Rental conditions"
              subtitle="Specify deposit expectations, move-in availability, and lease length."
            >
              <RentalConditionsFields
                conditions={conditions}
                onChange={setConditions}
              />
            </FormSectionCard>

            {/* 06 Photos & Video Walkthrough */}
            <FormSectionCard
              step="06"
              title="Photos & video walkthrough"
              subtitle="Upload clear photos or a short walkthrough video to build tenant confidence."
            >
              <MediaUploadFields
                coverPhoto={coverPhoto}
                onCoverPhotoChange={setCoverPhoto}
                additionalPhotos={additionalPhotos}
                onAdditionalPhotosChange={setAdditionalPhotos}
                videoWalkthrough={videoWalkthrough}
                onVideoWalkthroughChange={setVideoWalkthrough}
              />
            </FormSectionCard>

            {/* Bottom Action Bar */}
            <div
              className="lw-panel"
              style={{
                padding: "1rem 1.35rem",
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                gap: "1rem",
                flexWrap: "wrap",
              }}
            >
              <div style={{ fontSize: "0.84rem", color: "var(--lw-muted)" }}>
                Fields marked with <strong>*</strong> are required. Next, you
                can review your listing before posting.
              </div>

              <div
                style={{ display: "flex", alignItems: "center", gap: "0.65rem" }}
              >
                <Link to="/dashboard" className="lw-btn-ghost">
                  Cancel
                </Link>
                <button type="submit" className="lw-btn-primary">
                  Review Property →
                </button>
              </div>
            </div>
          </form>
        </main>
      </div>

      {/* Pre-Post Review Modal */}
      {reviewOpen && (
        <div
          className="lw-modal-backdrop"
          role="dialog"
          aria-modal="true"
          aria-labelledby="review-modal-title"
          onClick={() => !submitting && setReviewOpen(false)}
        >
          <div className="lw-modal-card" onClick={(e) => e.stopPropagation()}>
            <div className="lw-modal-header">
              <div>
                <div className="lw-eyebrow">Pre-publish check</div>
                <h2 id="review-modal-title" style={{ margin: 0, fontSize: "1.2rem" }}>
                  Review property before posting
                </h2>
              </div>
              <button
                type="button"
                className="lw-btn-ghost"
                onClick={() => setReviewOpen(false)}
                disabled={submitting}
              >
                ✕
              </button>
            </div>

            <div className="lw-modal-body">
              {coverPreviewUrl && (
                <img
                  src={coverPreviewUrl}
                  alt={title || "Cover preview"}
                  style={{
                    width: "100%",
                    maxHeight: "220px",
                    objectFit: "cover",
                    borderRadius: "10px",
                    border: "1px solid var(--lw-border)",
                  }}
                />
              )}

              <div>
                <div style={{ fontSize: "1.15rem", fontWeight: 700 }}>
                  {title || "Untitled property"}
                </div>
                <div style={{ fontSize: "0.86rem", color: "var(--lw-muted)" }}>
                  {selectedLocationSummary}
                  {landmark ? ` • Near ${landmark}` : ""}
                </div>
              </div>

              <div className="lw-review-grid">
                <div className="lw-review-box">
                  <div className="lw-review-label">Monthly Rent</div>
                  <div className="lw-review-val" style={{ color: "var(--lw-emerald)" }}>
                    KSh {Number(monthlyRent || 0).toLocaleString()}
                  </div>
                </div>

                <div className="lw-review-box">
                  <div className="lw-review-label">Property Type</div>
                  <div className="lw-review-val">{housingTypeLabel}</div>
                </div>

                <div className="lw-review-box">
                  <div className="lw-review-label">Availability</div>
                  <div className="lw-review-val">
                    {AVAILABILITY_LABELS[conditions.availability] || "Available now"}
                  </div>
                </div>

                <div className="lw-review-box">
                  <div className="lw-review-label">Security Deposit</div>
                  <div className="lw-review-val">
                    {conditions.securityDeposit
                      ? `KSh ${Number(conditions.securityDeposit).toLocaleString()}`
                      : "Not specified"}
                  </div>
                </div>
              </div>

              <div className="lw-review-box">
                <div className="lw-review-label">Specifications & Media</div>
                <div
                  className="lw-review-val"
                  style={{ fontSize: "0.86rem", fontWeight: 500 }}
                >
                  Bedrooms: {specs.bedrooms || "—"} • Bathrooms:{" "}
                  {specs.bathrooms || "—"} • Toilets: {specs.toilets || "—"} •
                  Furnishing:{" "}
                  {FURNISHING_LABELS[specs.furnishing] || "Not specified"} •
                  Extra photos: {additionalPhotos.length} • Video:{" "}
                  {videoWalkthrough ? videoWalkthrough.name : "None"}
                </div>
              </div>

              <div>
                <div className="lw-review-label" style={{ marginBottom: "0.35rem" }}>
                  Description
                </div>
                <p style={{ margin: 0, fontSize: "0.9rem", color: "#334155" }}>
                  {description}
                </p>
              </div>

              {amenities.length > 0 && (
                <div>
                  <div className="lw-review-label" style={{ marginBottom: "0.45rem" }}>
                    Selected Amenities ({amenities.length})
                  </div>
                  <div className="lw-chip-list">
                    {amenities.map((key) => (
                      <span key={key} className="lw-chip">
                        {key.replaceAll("_", " ")}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>

            <div className="lw-modal-footer">
              <button
                type="button"
                className="lw-btn-ghost"
                onClick={() => setReviewOpen(false)}
                disabled={submitting}
              >
                ← Back to Editing
              </button>
              <button
  type="button"
  className="lw-btn-primary"
  onClick={handlePublishProperty}
  disabled={submitting}
>
  {submitting
    ? isEditMode ? "Saving..." : "Posting..."
    : isEditMode ? "Save Changes" : "Confirm & Post Property"}
</button>
            </div>
          </div>
        </div>
      )}
            {/* M-Pesa Payment Modal */}
      {paymentOpen && (
        <div
          className="lw-modal-backdrop"
          role="dialog"
          aria-modal="true"
          aria-labelledby="payment-modal-title"
        >
          <div className="lw-modal-card">
            <div className="lw-modal-header">
              <div>
                <div className="lw-eyebrow">Listing verification</div>
                <h2 id="payment-modal-title" style={{ margin: 0, fontSize: "1.2rem" }}>
                  Complete M-Pesa payment
                </h2>
              </div>

              <button
                type="button"
                className="lw-btn-ghost"
                onClick={() => setPaymentOpen(false)}
                disabled={submitting}
              >
                ✕
              </button>
            </div>

            <div className="lw-modal-body">
              <div className="lw-review-box">
                <div className="lw-review-label">One-time listing fee</div>
                <div className="lw-review-val" style={{ fontSize: "1.5rem" }}>
                  KSh 100
                </div>
              </div>

              <label>
                <span>M-Pesa phone number</span>
                <input
                  type="tel"
                  placeholder="e.g. 0712345678"
                  value={phoneNumber}
                  onChange={(e) => setPhoneNumber(e.target.value)}
                  disabled={submitting}
                />
              </label>

              {paymentMessage && (
                <p style={{ fontSize: "0.9rem", color: "var(--lw-muted)" }}>
                  {paymentMessage}
                </p>
              )}

              {paymentStatus === "completed" && (
                <p>Payment confirmed.</p>
              )}
            </div>

            <div className="lw-modal-footer">
              <button
                type="button"
                className="lw-btn-ghost"
                onClick={() => setPaymentOpen(false)}
                disabled={submitting}
              >
                Close
              </button>

              <button
                type="button"
                className="lw-btn-primary"
                onClick={handleStartPayment}
                disabled={submitting}
              >
                {submitting ? "Processing..." : "Pay KSh 100"}
              </button>
            </div>
          </div>
        </div>
      )}
      </div>
  );
}