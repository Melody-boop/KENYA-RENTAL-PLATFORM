const AVAILABILITY_CHOICES = [
  { value: "NOW", label: "Available now" },
  { value: "NEXT_MONTH", label: "Available next month" },
  { value: "NEGOTIABLE", label: "Negotiable" },
];

export default function RentalConditionsFields({ conditions, onChange }) {
  const setField = (key, value) => {
    onChange({ ...conditions, [key]: value });
  };

  return (
    <div style={{ display: "grid", gap: "0.9rem" }}>
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))",
          gap: "0.85rem",
        }}
      >
        <label style={{ display: "grid", gap: "0.3rem" }}>
          <span>Security deposit (KSh) (optional)</span>
          <input
            type="number"
            min="0"
            placeholder="Optional"
            value={conditions.securityDeposit}
            onChange={(e) => setField("securityDeposit", e.target.value)}
            style={{ padding: "0.55rem 0.75rem", borderRadius: "8px" }}
          />
        </label>

        <label style={{ display: "grid", gap: "0.3rem" }}>
          <span>Availability</span>
          <select
            value={conditions.availability}
            onChange={(e) => setField("availability", e.target.value)}
            style={{ padding: "0.55rem 0.75rem", borderRadius: "8px" }}
          >
            {AVAILABILITY_CHOICES.map((opt) => (
              <option key={opt.value} value={opt.value}>
                {opt.label}
              </option>
            ))}
          </select>
        </label>

        <label style={{ display: "grid", gap: "0.3rem" }}>
          <span>Minimum rental period (months) (optional)</span>
          <input
            type="number"
            min="1"
            placeholder="Optional"
            value={conditions.minRentalMonths}
            onChange={(e) => setField("minRentalMonths", e.target.value)}
            style={{ padding: "0.55rem 0.75rem", borderRadius: "8px" }}
          />
        </label>
      </div>

      <label style={{ display: "grid", gap: "0.3rem" }}>
        <span>Additional rental requirements (optional)</span>
        <textarea
          rows={2}
          placeholder="Optional requirements, such as references or proof of income"
          value={conditions.rentalRequirements}
          onChange={(e) => setField("rentalRequirements", e.target.value)}
          style={{ padding: "0.55rem 0.75rem", borderRadius: "8px" }}
        />
      </label>

      <label style={{ display: "grid", gap: "0.3rem" }}>
        <span>Viewing instructions (optional)</span>
        <textarea
          rows={2}
          placeholder="Optional preferred viewing times or how to arrange a visit"
          value={conditions.viewingInstructions}
          onChange={(e) => setField("viewingInstructions", e.target.value)}
          style={{ padding: "0.55rem 0.75rem", borderRadius: "8px" }}
        />
      </label>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))",
          gap: "0.85rem",
        }}
      >
        <label style={{ display: "grid", gap: "0.3rem" }}>
          <span>Contact phone *</span>
          <input
            type="tel"
            placeholder="2547XXXXXXXX"
            value={conditions.contactPhone}
            onChange={(e) => setField("contactPhone", e.target.value)}
            style={{ padding: "0.55rem 0.75rem", borderRadius: "8px" }}
          />
        </label>

        <label style={{ display: "grid", gap: "0.3rem" }}>
          <span>WhatsApp phone (optional)</span>
          <input
            type="tel"
            placeholder="2547XXXXXXXX (optional)"
            value={conditions.whatsappPhone}
            onChange={(e) => setField("whatsappPhone", e.target.value)}
            style={{ padding: "0.55rem 0.75rem", borderRadius: "8px" }}
          />
        </label>
      </div>
    </div>
  );
}