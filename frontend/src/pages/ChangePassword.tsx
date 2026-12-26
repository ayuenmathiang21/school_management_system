import { useState } from "react";
import { authApi } from "../api/authApi";
import { normalizeApiError } from "../api/error";

export default function ChangePassword() {
  const [form, setForm] = useState({ current_password: "", new_password: "", confirm_password: "" });
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setMessage("");
    setError("");
    if (form.new_password !== form.confirm_password) {
      setError("New passwords do not match.");
      return;
    }
    setLoading(true);
    try {
      const response = await authApi.changePassword({ current_password: form.current_password, new_password: form.new_password });
      setMessage(response?.message ?? "Password changed successfully.");
      setForm({ current_password: "", new_password: "", confirm_password: "" });
    } catch (err) {
      setError(normalizeApiError(err).message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="page-section">
      <div className="page-header"><div><h1>Change Password</h1><p>Update your account password securely.</p></div></div>
      <form className="form-card" onSubmit={submit}>
        {message && <div className="success-message">{message}</div>}
        {error && <div className="error-message">{error}</div>}
        <label>Current password<input type="password" value={form.current_password} onChange={e => setForm({ ...form, current_password: e.target.value })} autoComplete="current-password" required /></label>
        <label>New password<input type="password" value={form.new_password} onChange={e => setForm({ ...form, new_password: e.target.value })} autoComplete="new-password" minLength={8} required /></label>
        <label>Confirm new password<input type="password" value={form.confirm_password} onChange={e => setForm({ ...form, confirm_password: e.target.value })} autoComplete="new-password" minLength={8} required /></label>
        <button type="submit" disabled={loading}>{loading ? "Changing…" : "Change password"}</button>
      </form>
    </section>
  );
}
