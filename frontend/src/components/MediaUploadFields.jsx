export default function MediaUploadFields({
  coverPhoto,
  onCoverPhotoChange,
  additionalPhotos,
  onAdditionalPhotosChange,
  videoWalkthrough,
  onVideoWalkthroughChange,
  maxAdditional = 10,
}) {
  const handleAdditionalFiles = (e) => {
    const chosen = Array.from(e.target.files || []);
    onAdditionalPhotosChange(chosen.slice(0, maxAdditional));
  };

  return (
    <div style={{ display: "grid", gap: "1rem" }}>
      <label style={{ display: "grid", gap: "0.3rem" }}>
        <span>Cover photograph (optional)</span>
        <input
          type="file"
          accept="image/*"
          onChange={(e) => onCoverPhotoChange(e.target.files?.[0] || null)}
        />
        <small style={{ opacity: 0.75 }}>
          Used as the main image in property search.
        </small>
      </label>

      <label style={{ display: "grid", gap: "0.3rem" }}>
        <span>
          Additional photographs (optional, up to {maxAdditional})
        </span>
        <input
          type="file"
          accept="image/*"
          multiple
          onChange={handleAdditionalFiles}
        />
        <small style={{ opacity: 0.75 }}>
          Select several images at once. Clear, well-lit photos help tenants
          understand the rooms and finishes. Images are optional.
        </small>
        {additionalPhotos.length > 0 && (
          <small>{additionalPhotos.length} additional photo(s) selected</small>
        )}
      </label>

      <label style={{ display: "grid", gap: "0.3rem" }}>
        <span>Video walkthrough (optional)</span>
        <input
          type="file"
          accept="video/*"
          onChange={(e) =>
            onVideoWalkthroughChange(e.target.files?.[0] || null)
          }
        />
        {videoWalkthrough && (
          <small>Selected video: {videoWalkthrough.name}</small>
        )}
      </label>
    </div>
  );
}