export default function FormSectionCard({ step, title, subtitle, children }) {
  return (
    <section className="lw-panel" style={{ padding: "1.35rem" }}>
      <div
        style={{
          display: "flex",
          alignItems: "flex-start",
          gap: "0.85rem",
          marginBottom: "1.1rem",
        }}
      >
        <span
          style={{
            minWidth: "2.1rem",
            height: "2.1rem",
            borderRadius: "8px",
            backgroundColor: "#ecfdf5",
            border: "1px solid #86efac",
            color: "#0f7647",
            fontWeight: 700,
            fontSize: "0.88rem",
            display: "inline-flex",
            alignItems: "center",
            justifyContent: "center",
            flexShrink: 0,
          }}
        >
          {step}
        </span>
        <div>
          <h2
            style={{
              margin: 0,
              fontSize: "1.12rem",
              fontWeight: 700,
              color: "#0f172a",
            }}
          >
            {title}
          </h2>
          {subtitle && (
            <p
              style={{
                margin: "0.2rem 0 0",
                fontSize: "0.86rem",
                color: "#64748b",
              }}
            >
              {subtitle}
            </p>
          )}
        </div>
      </div>

      <div style={{ display: "grid", gap: "0.95rem" }}>{children}</div>
    </section>
  );
}