
import { useState } from "react";
import type { FormEvent } from "react";

import {
  Link,
  useLocation,
  useNavigate,
} from "react-router-dom";

import { useAuth } from "../hooks/useAuth";
import { normalizeApiError } from "../api/error";

import "./Login.css";

function Login() {
  const navigate = useNavigate();
  const location = useLocation();

  const { login } = useAuth();

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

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
    <div className="login-page">
      {/* Header */}
      <header className="login-header">
        <div className="header-brand">
          <div className="header-brand-text">
            <span>SCHOOL</span>
            <span>MANAGEMENT SYSTEM</span>
          </div>
        </div>

        <div className="header-user-icon">
          <svg
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="1.7"
            aria-hidden="true"
          >
            <circle cx="12" cy="8" r="4" />
            <path d="M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7" />
          </svg>
        </div>
      </header>

      {/* Main */}
      <main className="login-main">
        <section className="login-card">
          <div className="login-brand">
            <span className="login-brand-school">
              SCHOOL
            </span>
            <span className="login-brand-key">
              PORTAL
            </span>
          </div>

          <h1>Guest Sign In</h1>

          <p className="login-description">
            Sign in using your school account to continue.
          </p>

          {error && (
            <div className="login-error" role="alert">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit}>
            <div className="login-field">
              <label htmlFor="username">
                Email or Username
              </label>

              <input
                id="username"
                type="text"
                value={username}
                onChange={(event) =>
                  setUsername(event.target.value)
                }
                placeholder="Enter your email or username"
                autoComplete="username"
                required
              />
            </div>

            <div className="login-field">
              <label htmlFor="password">
                Password
              </label>

              <div className="password-input-wrapper">
                <input
                  id="password"
                  type={showPassword ? "text" : "password"}
                  value={password}
                  onChange={(event) =>
                    setPassword(event.target.value)
                  }
                  placeholder="Enter your password"
                  autoComplete="current-password"
                  required
                />

                <button
                  type="button"
                  className="password-toggle"
                  onClick={() =>
                    setShowPassword((current) => !current)
                  }
                  aria-label={
                    showPassword
                      ? "Hide password"
                      : "Show password"
                  }
                >
                  {showPassword ? (
                    <svg
                      viewBox="0 0 24 24"
                      fill="none"
                      stroke="currentColor"
                      strokeWidth="1.8"
                      aria-hidden="true"
                    >
                      <path d="M3 3l18 18" />
                      <path d="M10.6 10.6a2 2 0 002.8 2.8" />
                      <path d="M9.9 5.2A11 11 0 0112 5c5 0 9 4.5 10 7-0.4 1-1.3 2.3-2.5 3.5" />
                      <path d="M6.2 6.2C3.8 7.7 2.4 10.4 2 12c1 2.5 5 7 10 7 1.1 0 2.1-.2 3-.6" />
                    </svg>
                  ) : (
                    <svg
                      viewBox="0 0 24 24"
                      fill="none"
                      stroke="currentColor"
                      strokeWidth="1.8"
                      aria-hidden="true"
                    >
                      <path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7-10-7-10-7z" />
                      <circle cx="12" cy="12" r="3" />
                    </svg>
                  )}
                </button>
              </div>
            </div>

            <button
              type="submit"
              className="login-submit"
              disabled={loading}
            >
              {loading ? "SIGNING IN..." : "SIGN IN"}
            </button>
          </form>

          <div className="login-divider" />

          <div className="forgot-password-container">
            <Link
              to="/forgot-password"
              className="forgot-password-link"
            >
              FORGOT YOUR PASSWORD?
            </Link>
          </div>
        </section>
      </main>

      {/* Footer */}
      <footer className="login-footer">
        <div className="footer-links">
          <Link to="/forgot-password">
            Account Assistance
          </Link>
        </div>

        <p className="copyright">
          © {new Date().getFullYear()} School Management System.
          All rights reserved.
        </p>

        <p className="legal-notice">
          This system is intended for authorized students,
          teachers, administrators and other approved users.
          <br />
          Unauthorized access or use of this system is prohibited.
        </p>
      </footer>
    </div>
  );
}

export default Login;
