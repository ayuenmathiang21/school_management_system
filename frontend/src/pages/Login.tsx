import { useState } from "react";
import type { FormEvent } from "react";

import {
  Link,
  useLocation,
  useNavigate,
} from "react-router-dom";

import { useAuth } from "../hooks/useAuth";
import { normalizeApiError } from "../api/error";

function Login() {
  const navigate = useNavigate();
  const location = useLocation();

  const { login } = useAuth();

  const [username, setUsername] =
    useState("");

  const [password, setPassword] =
    useState("");

  const [error, setError] =
    useState("");

  const [loading, setLoading] =
    useState(false);

  async function handleSubmit(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    setError("");
    setLoading(true);

    try {
      await login(username, password);

      const state = location.state as
        | { from?: string }
        | null;

      navigate(state?.from || "/dashboard", {
        replace: true,
      });
    } catch (err) {
      setError(normalizeApiError(err).message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="login-container">
      <form
        className="login-card"
        onSubmit={handleSubmit}
      >
        <h1>School Management System</h1>

        <p>
          Sign in to your account
        </p>

        {error && (
          <div className="error-message">
            {error}
          </div>
        )}

        <label>
          Username

          <input
            value={username}
            onChange={(event) =>
              setUsername(event.target.value)
            }
            required
            autoComplete="username"
          />
        </label>

        <label>
          Password

          <input
            type="password"
            value={password}
            onChange={(event) =>
              setPassword(event.target.value)
            }
            required
            autoComplete="current-password"
          />
        </label>

        <Link className="forgot-link" to="/forgot-password">Forgot password?</Link>

        <button
          type="submit"
          disabled={loading}
        >
          {loading ? "Signing in..." : "Sign In"}
        </button>
      </form>
    </div>
  );
}

export default Login;