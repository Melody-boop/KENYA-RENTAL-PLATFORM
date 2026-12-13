const FURNISHING_OPTIONS = [
  { value: "", label: "---------" },
  { value: "UNFURNISHED", label: "Unfurnished" },
  { value: "SEMI_FURNISHED", label: "Semi-furnished" },
  { value: "FURNISHED", label: "Furnished" },
];

export default function PropertySpecsFields({ specs, onChange }) {
  const setField = (key, value) => {
    onChange({ ...specs, [key]: value });
  };

  return (
    <div style={{ display: "grid", gap: "0.9rem" }}>
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))",
          gap: "0.85rem",
        }}
      >
        <label style={{ display: "grid", gap: "0.3rem" }}>
          <span>Bedrooms</span>
          <input
            type="number"
            min="0"
            placeholder="Optional"
            value={specs.bedrooms}
            onChange={(e) => setField("bedrooms", e.target.value)}
            style={{ padding: "0.55rem 0.75rem", borderRadius: "8px" }}
          />
        </label>

        <label style={{ display: "grid", gap: "0.3rem" }}>
          <span>Bathrooms</span>
          <input
            type="number"
            min="0"
            placeholder="Optional"
            value={specs.bathrooms}
            onChange={(e) => setField("bathrooms", e.target.value)}
            style={{ padding: "0.55rem 0.75rem", borderRadius: "8px" }}
          />
        </label>

        <label style={{ display: "grid", gap: "0.3rem" }}>
          <span>Toilets</span>
          <input
            type="number"
            min="0"
            placeholder="Optional"
            value={specs.toilets}
            onChange={(e) => setField("toilets", e.target.value)}
            style={{ padding: "0.55rem 0.75rem", borderRadius: "8px" }}
          />
        </label>

        <label style={{ display: "grid", gap: "0.3rem" }}>
          <span>Furnishing</span>
          <select
            value={specs.furnishing}
            onChange={(e) => setField("furnishing", e.target.value)}
            style={{ padding: "0.55rem 0.75rem", borderRadius: "8px" }}
          >
            {FURNISHING_OPTIONS.map((opt) => (
              <option key={opt.value} value={opt.value}>
                {opt.label}
              </option>
            ))}
          </select>
        </label>
      </div>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))",
          gap: "0.85rem",
          alignItems: "center",
        }}
      >
        <label style={{ display: "grid", gap: "0.3rem" }}>
          <span>Floor number</span>
          <input
            type="number"
            placeholder="Optional; ground floor is 0"
            value={specs.floorNumber}
            onChange={(e) => setField("floorNumber", e.target.value)}
            style={{ padding: "0.55rem 0.75rem", borderRadius: "8px" }}
          />
        </label>

        <label style={{ display: "grid", gap: "0.3rem" }}>
          <span>Size (m²)</span>
          <input
            type="number"
            min="0"
            step="any"
            placeholder="Optional"
            value={specs.sizeSqm}
            onChange={(e) => setField("sizeSqm", e.target.value)}
            style={{ padding: "0.55rem 0.75rem", borderRadius: "8px" }}
          />
        </label>

        <label
          style={{
            display: "flex",
            alignItems: "center",
            gap: "0.5rem",
            paddingTop: "1.2rem",
            cursor: "pointer",
          }}
        >
          <input
            type="checkbox"
            checked={Boolean(specs.parkingAvailable)}
            onChange={(e) => setField("parkingAvailable", e.target.checked)}
          />
          <span>Parking available</span>
        </label>
      </div>
    </div>
  );
}