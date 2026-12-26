import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";

import { dashboardApi } from "../api/services/coreApi";
import { normalizeApiError } from "../api/error";
import { useAuth } from "../hooks/useAuth";
import { PERMISSIONS } from "../constants/permissions";
import { ROUTES } from "../routes/routePaths";

// ============================================================
// Types
// ============================================================

type Overview = {
  students: number;
  active_students: number;
  teachers: number;
  classes: number;
  attendance_records: number;
  exams: number;
  invoices: number;
  payments: number;
  outstanding_balance: number;
  unread_notifications: number;
};

type Summary = {
  total_users: number;
  active_users: number;
  inactive_users: number;
  locked_users: number;
  roles: number;
  permissions: number;
  active_sessions: number;
  unread_notifications: number;
  audit_logs: number;
};

type Activity = {
  id: number;
  user: string;
  module: string;
  action: string;
  description: string;
  created_at: string;
};

type Health = {
  status: "healthy" | "degraded" | string;
  database: string;
  cache: string;
  debug: boolean;
  python_version: string;
  django_version: string;
  server_time: string;
};

// ============================================================
// Formatters
// ============================================================

const numberFormatter = new Intl.NumberFormat(undefined, {
  maximumFractionDigits: 0,
});

const moneyFormatter = new Intl.NumberFormat(undefined, {
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});

// ============================================================
// Helpers
// ============================================================

function formatDate(value: string) {
  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return value;
  }

  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(date);
}

// ============================================================
// Stat Card
// ============================================================

function StatCard({
  label,
  value,
  hint,
}: {
  label: string;
  value: string | number;
  hint?: string;
}) {
  return (
    <article className="dashboard-stat-card">
      <span>{label}</span>

      <strong>
        {typeof value === "number"
          ? numberFormatter.format(value)
          : value}
      </strong>

      {hint && <small>{hint}</small>}
    </article>
  );
}

// ============================================================
// Dashboard
// ============================================================

export default function Dashboard() {
  const { user, hasPermission } = useAuth();

  const [overview, setOverview] =
    useState<Overview | null>(null);

  const [summary, setSummary] =
    useState<Summary | null>(null);

  const [activities, setActivities] =
    useState<Activity[]>([]);

  const [health, setHealth] =
    useState<Health | null>(null);

  const [loading, setLoading] =
    useState(true);

  const [error, setError] =
    useState("");

  // ==========================================================
  // Load Dashboard
  // ==========================================================

  const loadDashboard = async () => {
    setLoading(true);
    setError("");

    const results = await Promise.allSettled([
      dashboardApi.overview(),
      dashboardApi.summary(),
      dashboardApi.recentActivity(),
      dashboardApi.systemHealth(),
    ]);

    const [
      overviewResult,
      summaryResult,
      activityResult,
      healthResult,
    ] = results;

    const failures: string[] = [];

    // --------------------------------------------------------
    // Overview
    // --------------------------------------------------------

    if (overviewResult.status === "fulfilled") {
      setOverview(
        overviewResult.value as Overview,
      );
    } else {
      failures.push(
        normalizeApiError(
          overviewResult.reason,
        ).message,
      );
    }

    // --------------------------------------------------------
    // Summary
    // --------------------------------------------------------

    if (summaryResult.status === "fulfilled") {
      setSummary(
        summaryResult.value as Summary,
      );
    } else {
      failures.push(
        normalizeApiError(
          summaryResult.reason,
        ).message,
      );
    }

    // --------------------------------------------------------
    // Activities
    // --------------------------------------------------------

    if (activityResult.status === "fulfilled") {
      setActivities(
        (activityResult.value as Activity[]) ?? [],
      );
    } else {
      failures.push(
        normalizeApiError(
          activityResult.reason,
        ).message,
      );
    }

    // --------------------------------------------------------
    // Health
    // --------------------------------------------------------

    if (healthResult.status === "fulfilled") {
      setHealth(
        healthResult.value as Health,
      );
    } else {
      failures.push(
        normalizeApiError(
          healthResult.reason,
        ).message,
      );
    }

    // --------------------------------------------------------
    // Errors
    // --------------------------------------------------------

    if (failures.length === results.length) {
      setError(
        failures[0] ||
          "The dashboard could not be loaded.",
      );
    } else if (failures.length) {
      setError(
        "Some dashboard information could not be loaded. The available information is shown below.",
      );
    }

    setLoading(false);
  };

  // ==========================================================
  // Initial Dashboard Load
  // ==========================================================

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void loadDashboard();
  }, []);

  // ==========================================================
  // Active Student Rate
  // ==========================================================

  const activeRate = useMemo(() => {
    if (!overview?.students) {
      return 0;
    }

    return Math.round(
      (overview.active_students /
        overview.students) *
        100,
    );
  }, [overview]);

  // ==========================================================
  // Quick Actions
  // ==========================================================

  const quickActions = [
    hasPermission(PERMISSIONS.STUDENTS) && {
      label: "Add student",
      to: "/students/create",
    },

    hasPermission(PERMISSIONS.ATTENDANCE) && {
      label: "Take attendance",
      to: "/attendance/sessions",
    },

    hasPermission(PERMISSIONS.EXAMINATIONS) && {
      label: "Enter marks",
      to: "/examinations/marks",
    },

    hasPermission(PERMISSIONS.FEES) && {
      label: "View invoices",
      to: "/fees/invoices",
    },
  ].filter(Boolean) as {
    label: string;
    to: string;
  }[];

  // ==========================================================
  // Loading State
  // ==========================================================

  if (loading && !overview) {
    return (
      <section className="dashboard-page">
        <div className="dashboard-loading">
          <span
            className="loading-spinner"
            aria-hidden="true"
          />

          <p>Loading dashboard...</p>
        </div>
      </section>
    );
  }

  // ==========================================================
  // Fatal Error
  // ==========================================================

  if (!overview && error) {
    return (
      <section className="dashboard-page">
        <div className="dashboard-error">
          <h1>Dashboard unavailable</h1>

          <p>{error}</p>

          <button
            className="primary-button"
            type="button"
            onClick={() =>
              void loadDashboard()
            }
          >
            Try again
          </button>
        </div>
      </section>
    );
  }

  // ==========================================================
  // Render
  // ==========================================================

  return (
    <section className="dashboard-page">

      {/* ======================================================
          Header
      ====================================================== */}

      <div className="dashboard-header">

        <div>

          <p className="eyebrow">
            Overview
          </p>

          <h1>
            Good day,{" "}
            {user?.first_name ||
              user?.username ||
              "User"}
          </h1>

          <p className="dashboard-subtitle">
            A live operational snapshot from
            the school management system.
          </p>

        </div>

        <button
          className="secondary-button"
          type="button"
          onClick={() =>
            void loadDashboard()
          }
          disabled={loading}
        >
          {loading
            ? "Refreshing..."
            : "Refresh data"}
        </button>

      </div>

      {/* ======================================================
          Notice
      ====================================================== */}

      {error && (
        <div
          className="dashboard-notice"
          role="status"
        >
          {error}
        </div>
      )}

      {/* ======================================================
          Statistics
      ====================================================== */}

      <div className="dashboard-stat-grid">

        <StatCard
          label="Total students"
          value={overview?.students ?? 0}
          hint={`${activeRate}% currently active`}
        />

        <StatCard
          label="Teachers"
          value={overview?.teachers ?? 0}
        />

        <StatCard
          label="Classes"
          value={overview?.classes ?? 0}
        />

        <StatCard
          label="Attendance records"
          value={
            overview?.attendance_records ?? 0
          }
        />

        <StatCard
          label="Examinations"
          value={overview?.exams ?? 0}
        />

        <StatCard
          label="Invoices"
          value={overview?.invoices ?? 0}
        />

        <StatCard
          label="Payments"
          value={overview?.payments ?? 0}
        />

        <StatCard
          label="Outstanding balance"
          value={moneyFormatter.format(
            overview?.outstanding_balance ?? 0,
          )}
        />

      </div>

      {/* ======================================================
          Main Grid
      ====================================================== */}

      <div className="dashboard-main-grid">

        {/* ====================================================
            Recent Activity
        ==================================================== */}

        <section className="dashboard-panel">

          <div className="panel-heading">

            <div>

              <h2>
                Recent activity
              </h2>

              <p>
                Latest activity recorded by
                the backend.
              </p>

            </div>

          </div>

          {activities.length ? (
            <div className="activity-list">

              {activities
                .slice(0, 8)
                .map((activity) => (
                  <article
                    className="activity-item"
                    key={activity.id}
                  >

                    <span
                      className="activity-dot"
                      aria-hidden="true"
                    />

                    <div>

                      <strong>
                        {activity.action ||
                          "Activity"}
                      </strong>

                      <p>
                        {activity.description ||
                          `${activity.module} activity by ${activity.user}`}
                      </p>

                      <small>
                        {activity.user} ·{" "}
                        {formatDate(
                          activity.created_at,
                        )}
                      </small>

                    </div>

                  </article>
                ))}

            </div>
          ) : (
            <div className="dashboard-empty">

              <strong>
                No recent activity
              </strong>

              <p>
                There are no activity
                records to display.
              </p>

            </div>
          )}

        </section>

        {/* ====================================================
            Side Column
        ==================================================== */}

        <aside className="dashboard-side-column">

          {/* ==================================================
              System Health
          ================================================== */}

          <section className="dashboard-panel">

            <div className="panel-heading">

              <div>

                <h2>
                  System health
                </h2>

                <p>
                  Current application status.
                </p>

              </div>

              <span
                className={`health-pill ${
                  health?.status ===
                  "healthy"
                    ? "healthy"
                    : "degraded"
                }`}
              >
                {health?.status ??
                  "Unknown"}
              </span>

            </div>

            {health && (
              <div className="health-list">

                <div>
                  <span>
                    Database
                  </span>

                  <strong>
                    {health.database}
                  </strong>
                </div>

                <div>
                  <span>
                    Cache
                  </span>

                  <strong>
                    {health.cache}
                  </strong>
                </div>

                <div>
                  <span>
                    Django
                  </span>

                  <strong>
                    {health.django_version}
                  </strong>
                </div>

                <div>
                  <span>
                    Python
                  </span>

                  <strong>
                    {health.python_version}
                  </strong>
                </div>

              </div>
            )}

          </section>

          {/* ==================================================
              Quick Actions
          ================================================== */}

          <section className="dashboard-panel">

            <div className="panel-heading">

              <div>

                <h2>
                  Quick actions
                </h2>

                <p>
                  Jump to common tasks.
                </p>

              </div>

            </div>

            <div className="quick-actions">

              {quickActions.length ? (
                quickActions.map(
                  (action) => (
                    <Link
                      key={action.to}
                      to={action.to}
                      className="quick-action"
                    >
                      {action.label}

                      <span aria-hidden="true">
                        →
                      </span>
                    </Link>
                  ),
                )
              ) : (
                <p className="muted-text">
                  No quick actions are
                  available for your
                  permissions.
                </p>
              )}

            </div>

          </section>

        </aside>

      </div>

      {/* ======================================================
          Bottom Grid
      ====================================================== */}

      <div className="dashboard-bottom-grid">

        {/* ====================================================
            Administration Snapshot
        ==================================================== */}

        <section className="dashboard-panel">

          <div className="panel-heading">

            <div>

              <h2>
                Administration snapshot
              </h2>

              <p>
                Core system figures from
                the backend.
              </p>

            </div>

          </div>

          <div className="mini-stat-grid">

            <div>
              <span>
                Total users
              </span>

              <strong>
                {numberFormatter.format(
                  summary?.total_users ?? 0,
                )}
              </strong>
            </div>

            <div>
              <span>
                Active users
              </span>

              <strong>
                {numberFormatter.format(
                  summary?.active_users ?? 0,
                )}
              </strong>
            </div>

            <div>
              <span>
                Active sessions
              </span>

              <strong>
                {numberFormatter.format(
                  summary?.active_sessions ?? 0,
                )}
              </strong>
            </div>

            <div>
              <span>
                Locked users
              </span>

              <strong>
                {numberFormatter.format(
                  summary?.locked_users ?? 0,
                )}
              </strong>
            </div>

            <div>
              <span>
                Unread notifications
              </span>

              <strong>
                {numberFormatter.format(
                  summary?.unread_notifications ??
                    overview?.unread_notifications ??
                    0,
                )}
              </strong>
            </div>

            <div>
              <span>
                Audit records
              </span>

              <strong>
                {numberFormatter.format(
                  summary?.audit_logs ?? 0,
                )}
              </strong>
            </div>

          </div>

        </section>

        {/* ====================================================
            Notifications
        ==================================================== */}

        <section className="dashboard-panel dashboard-callout">

          <p className="eyebrow">
            Stay informed
          </p>

          <h2>
            {overview?.unread_notifications ??
              0}{" "}
            unread notification
            {overview?.unread_notifications ===
            1
              ? ""
              : "s"}
          </h2>

          <p>
            Review your latest school
            notifications and
            announcements.
          </p>

          <Link
            to={ROUTES.notifications}
            className="primary-button"
          >
            Open notifications
          </Link>

        </section>

      </div>

    </section>
  );
}