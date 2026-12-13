import { useEffect, useState } from "react";
import api from "../api";

export default function ProfilePage() {
  const [form, setForm] = useState({
    first_name: "",
    last_name: "",
    email: "",
    phone_number: "",
  });
  const [roles, setRoles] = useState({ is_landlord: false, is_tenant: false });
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  useEffect(() => {
    setLoading(true);
    setError("");
    api
      .get("/api/profile/")
      .then((res) => {
        setForm({
          first_name: res.data.first_name || "",
          last_name: res.data.last_name || "",
          email: res.data.email || "",
          phone_number: res.data.phone_number || "",
        });
        setRoles({
          is_landlord: Boolean(res.data.is_landlord),
          is_tenant: Boolean(res.data.is_tenant),
        });
      })
      .catch((err) => {
        setError(
          err.response?.data?.detail ||
            "Could not load profile. Make sure you are logged in."
        );
      })
      .finally(() => setLoading(false));
  }, []);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setForm((prev) => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSaving(true);
    setError("");
    setMessage("");
    try {
      const res = await api.patch("/api/profile/", form);
      setForm({
        first_name: res.data.first_name || "",
        last_name: res.data.last_name || "",
        email: res.data.email || "",
        phone_number: res.data.phone_number || "",
      });
      setMessage("Profile updated successfully.");
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          JSON.stringify(err.response?.data) ||
          "Failed to update profile."
      );
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <p>Loading profile...</p>;

  return (
    <div>
      <h1>My Profile</h1>
      {error && <p>{error}</p>}
      {message && <p>{message}</p>}

      <p>
        <strong>Account Role:</strong>{" "}
        {[roles.is_landlord && "Landlord", roles.is_tenant && "Tenant"]
          .filter(Boolean)
          .join(" & ") || "Standard User"}
      </p>

      <form onSubmit={handleSubmit}>
        <div>
          <label>First Name</label>
          <br />
          <input
            type="text"
            name="first_name"
            value={form.first_name}
            onChange={handleChange}
          />
        </div>

        <div>
          <label>Last Name</label>
          <br />
          <input
            type="text"
            name="last_name"
            value={form.last_name}
            onChange={handleChange}
          />
        </div>

        <div>
          <label>Email</label>
          <br />
          <input
            type="email"
            name="email"
            value={form.email}
            onChange={handleChange}
          />
        </div>

        <div>
          <label>Phone Number</label>
          <br />
          <input
            type="text"
            name="phone_number"
            placeholder="e.g. 254712345678"
            value={form.phone_number}
            onChange={handleChange}
          />
        </div>

        <br />
        <button type="submit" disabled={saving}>
          {saving ? "Saving..." : "Save Changes"}
        </button>
      </form>
    </div>
  );
}