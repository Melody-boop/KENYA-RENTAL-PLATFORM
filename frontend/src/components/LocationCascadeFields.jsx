export default function LocationCascadeFields({
  counties = [],
  towns = [],
  neighborhoods = [],
  countyId,
  townId,
  neighborhoodId,
  onCountyChange,
  onTownChange,
  onNeighborhoodChange,
  allOptionLabel = "Select",
  optionalSuffix = " (optional)",
}) {
  const filteredTowns = countyId
    ? towns.filter((t) => String(t.county_id ?? t.county) === String(countyId))
    : towns;

  const filteredNeighborhoods = townId
    ? neighborhoods.filter(
        (n) => String(n.town_id ?? n.town) === String(townId)
      )
    : neighborhoods;

  return (
    <>
      <label style={{ display: "grid", gap: "0.3rem" }}>
        <span>County</span>
        <select
          value={countyId}
          onChange={(e) => {
            onCountyChange(e.target.value);
            onTownChange("");
            onNeighborhoodChange("");
          }}
          style={{ padding: "0.55rem 0.75rem", borderRadius: "8px" }}
        >
          <option value="">
            {allOptionLabel} County{optionalSuffix}
          </option>
          {counties.map((c) => (
            <option key={c.id} value={c.id}>
              {c.name}
            </option>
          ))}
        </select>
      </label>

      <label style={{ display: "grid", gap: "0.3rem" }}>
        <span>Town</span>
        <select
          value={townId}
          onChange={(e) => {
            onTownChange(e.target.value);
            onNeighborhoodChange("");
          }}
          style={{ padding: "0.55rem 0.75rem", borderRadius: "8px" }}
        >
          <option value="">
            {allOptionLabel} Town{optionalSuffix}
          </option>
          {filteredTowns.map((t) => (
            <option key={t.id} value={t.id}>
              {t.name}
            </option>
          ))}
        </select>
      </label>

      <label style={{ display: "grid", gap: "0.3rem" }}>
        <span>Neighborhood</span>
        <select
          value={neighborhoodId}
          onChange={(e) => onNeighborhoodChange(e.target.value)}
          style={{ padding: "0.55rem 0.75rem", borderRadius: "8px" }}
        >
          <option value="">
            {allOptionLabel} Neighborhood{optionalSuffix}
          </option>
          {filteredNeighborhoods.map((n) => (
            <option key={n.id} value={n.id}>
              {n.name}
            </option>
          ))}
        </select>
      </label>
    </>
  );
}