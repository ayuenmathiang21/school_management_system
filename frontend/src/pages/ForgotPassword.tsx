import { useState } from "react";
import { authApi } from "../api/authApi";
import { normalizeApiError } from "../api/error";

export default function ForgotPassword() {
  const [email, setEmail] = useState(""); const [message, setMessage] = useState(""); const [error, setError] = useState(""); const [loading, setLoading] = useState(false);
  async function submit(e: React.FormEvent) { e.preventDefault(); setError(""); setMessage(""); setLoading(true); try { setMessage((await authApi.requestPasswordReset(email)).message); } catch (err) { setError(normalizeApiError(err).message); } finally { setLoading(false); } }
  return <form className="form-card auth-card" onSubmit={submit}><h1>Forgot password</h1><p>Enter your account email. If it exists, reset instructions will be sent.</p>{message && <div className="success-message">{message}</div>}{error && <div className="error-message">{error}</div>}<label>Email<input type="email" value={email} onChange={e=>setEmail(e.target.value)} required autoComplete="email" /></label><button disabled={loading}>{loading ? "Sending…" : "Send reset instructions"}</button></form>;
}
