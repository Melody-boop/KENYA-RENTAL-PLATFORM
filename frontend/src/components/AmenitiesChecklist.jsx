const AMENITY_ITEMS = [
  { key: "water_supply", label: "Water supply" },
  { key: "borehole", label: "Borehole" },
  { key: "electricity", label: "Electricity" },
  { key: "internet", label: "Internet" },
  { key: "security_personnel", label: "Security personnel" },
  { key: "cctv", label: "CCTV" },
  { key: "gated_compound", label: "Gated compound" },
  { key: "parking", label: "Parking" },
  { key: "balcony", label: "Balcony" },
  { key: "swimming_pool", label: "Swimming pool" },
  { key: "gym", label: "Gym" },
  { key: "laundry_facilities", label: "Laundry facilities" },
  { key: "backup_generator", label: "Backup generator" },
  { key: "lift", label: "Lift" },
  { key: "hot_shower", label: "Hot shower" },
  { key: "built_in_wardrobes", label: "Built-in wardrobes" },
];

export default function AmenitiesChecklist({ selected = [], onChange }) {
  const toggleAmenity = (key) => {
    if (selected.includes(key)) {
      onChange(selected.filter((item) => item !== key));
    } else {
      onChange([...selected, key]);
    }
  };

  return (
    <div
      style={{
        display: "grid",
        gridTemplateColumns: "repeat(auto-fill, minmax(185px, 1fr))",
        gap: "0.65rem",
      }}
    >
      {AMENITY_ITEMS.map((item) => {
        const isChecked = selected.includes(item.key);
        return (
         <label
            key={item.key}
            style={{
              display: "flex",
              alignItems: "center",
              gap: "0.55rem",
              padding: "0.6rem 0.8rem",
              borderRadius: "8px",
              backgroundColor: isChecked ? "#ecfdf5" : "#ffffff",
              color: "#0f172a",
              border: `1px solid ${isChecked ? "#0f7647" : "#e2e8f0"}`,
              fontSize: "0.88rem",
              fontWeight: isChecked ? 600 : 500,
              cursor: "pointer",
            }}
          >
            <input
              type="checkbox"
              checked={isChecked}
              onChange={() => toggleAmenity(item.key)}
            />
            <span>{item.label}</span>
          </label>
        );
      })}
    </div>
  );
}