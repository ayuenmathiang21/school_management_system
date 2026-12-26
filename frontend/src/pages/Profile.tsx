import { useState } from "react";
import { authApi } from "../api/authApi";
import { normalizeApiError } from "../api/error";
import { useAuth } from "../hooks/useAuth";

export default function Profile() {
  const { user, refreshUser } = useAuth();
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [form, setForm] = useState({
    first_name: user?.first_name ?? "",
    last_name: user?.last_name ?? "",
    email: user?.email ?? "",
  });

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setMessage("");
    setError("");
    setLoading(true);
    try {
      await authApi.updateProfile(form);
      await refreshUser();
      setMessage("Profile updated successfully.");
    } catch (err) {
      setError(normalizeApiError(err).message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="page-section">
      <div className="page-header"><div><h1>My Profile</h1><p>Manage your account information.</p></div></div>
      <form className="form-card" onSubmit={submit}>
        {message && <div className="success-message">{message}</div>}
        {error && <div className="error-message">{error}</div>}
        <label>Username<input value={user?.username ?? ""} disabled /></label>
        <label>First name<input value={form.first_name} onChange={e => setForm({ ...form, first_name: e.target.value })} /></label>
        <label>Last name<input value={form.last_name} onChange={e => setForm({ ...form, last_name: e.target.value })} /></label>
        <label>Email<input type="email" value={form.email} onChange={e => setForm({ ...form, email: e.target.value })} /></label>
        <button type="submit" disabled={loading}>{loading ? "Saving…" : "Save changes"}</button>
      </form>
    </section>
  );
}
