
import { useEffect, useMemo, useState } from "react";
import { NavLink, Outlet, useLocation } from "react-router-dom";

import { dashboardApi } from "../api/services/coreApi";
import { useAuth } from "../hooks/useAuth";
import { PERMISSIONS } from "../constants/permissions";
import { ROUTES } from "../routes/routePaths";
import HealthMenu from "../components/common/HealthMenu";

// ============================================================
// Types
// ============================================================

interface NavItem {
  path: string;
  label: string;
  permission?: string;
}

interface NavGroup {
  label: string;
  items: NavItem[];
}

interface Health {
  status: "healthy" | "degraded" | string;
  database: string;
  cache: string;
  debug: boolean;
  python_version: string;
  django_version: string;
  server_time: string;
}

interface HealthItem {
  label: string;
  value: string;
}

// ============================================================
// Navigation Groups
// ============================================================

const groups: NavGroup[] = [
  {
    label: "Overview",
    items: [
      { path: ROUTES.dashboard, label: "Dashboard" },
    ],
  },
  {
    label: "People",
    items: [
      {
        path: ROUTES.students,
        label: "Students",
        permission: PERMISSIONS.STUDENTS,
      },
      {
        path: ROUTES.parents,
        label: "Parents",
        permission: PERMISSIONS.STUDENTS,
      },
      {
        path: ROUTES.teachers,
        label: "Teachers",
        permission: PERMISSIONS.TEACHERS,
      },
    ],
  },
  {
    label: "Academics",
    items: [
      {
        path: "/academics/departments",
        label: "Departments",
        permission: PERMISSIONS.ACADEMICS,
      },
      {
        path: "/academics/years",
        label: "Academic Years",
        permission: PERMISSIONS.ACADEMICS,
      },
      {
        path: "/academics/terms",
        label: "Terms",
        permission: PERMISSIONS.ACADEMICS,
      },
      {
        path: "/academics/classrooms",
        label: "Classrooms",
        permission: PERMISSIONS.ACADEMICS,
      },
      {
        path: "/academics/classes",
        label: "Classes",
        permission: PERMISSIONS.ACADEMICS,
      },
      {
        path: "/academics/sections",
        label: "Sections",
        permission: PERMISSIONS.ACADEMICS,
      },
      {
        path: "/academics/subjects",
        label: "Subjects",
        permission: PERMISSIONS.ACADEMICS,
      },
      {
        path: "/academics/timetables",
        label: "Timetables",
        permission: PERMISSIONS.ACADEMICS,
      },
    ],
  },
  {
    label: "Operations",
    items: [
      {
        path: "/attendance/sessions",
        label: "Attendance",
        permission: PERMISSIONS.ATTENDANCE,
      },
      {
        path: ROUTES.examinations,
        label: "Examinations",
        permission: PERMISSIONS.EXAMINATIONS,
      },
      {
        path: "/fees/categories",
        label: "Fees",
        permission: PERMISSIONS.FEES,
      },
      {
        path: ROUTES.reports,
        label: "Reports",
        permission: PERMISSIONS.REPORTS,
      },
    ],
  },
  {
    label: "Communication",
    items: [
      {
        path: ROUTES.notifications,
        label: "Notifications",
      },
    ],
  },
];

// ============================================================
// Breadcrumb Titles
// ============================================================

const titleMap: Record<string, string> = {
  dashboard: "Dashboard",
  students: "Students",
  parents: "Parents",
  teachers: "Teachers",
  academics: "Academics",
  attendance: "Attendance",
  examinations: "Examinations",
  fees: "Fees",
  reports: "Reports",
  notifications: "Notifications",
  users: "Users",
  settings: "Settings",
  profile: "Profile",
  "change-password": "Change Password",
  departments: "Departments",
  years: "Academic Years",
  terms: "Terms",
  classrooms: "Classrooms",
  classes: "Classes",
  sections: "Sections",
  subjects: "Subjects",
  timetables: "Timetables",
  sessions: "Attendance Sessions",
  records: "Attendance Records",
  types: "Exam Types",
  schedules: "Exam Schedules",
  marks: "Student Marks",
  "report-cards": "Report Cards",
  publications: "Result Publications",
  categories: "Fee Categories",
  payments: "Payments",
  receipts: "Receipts",
  invoices: "Invoices",
  balances: "Student Balances",
};

// ============================================================
// Helpers
// ============================================================

function getInitials(
  user?: {
    first_name?: string;
    last_name?: string;
    username?: string;
  } | null,
) {
  const name = `${user?.first_name ?? ""} ${
    user?.last_name ?? ""
  }`.trim();

  return (name || user?.username || "U")
    .slice(0, 2)
    .toUpperCase();
}

// ============================================================
// Dashboard Layout
// ============================================================

export default function DashboardLayout() {
  const { user, logout, hasPermission, isAdmin } = useAuth();

  const location = useLocation();

  // ----------------------------------------------------------
  // UI State
  // ----------------------------------------------------------

  const [mobileOpen, setMobileOpen] = useState(false);
  const [profileOpen, setProfileOpen] = useState(false);

  // ----------------------------------------------------------
  // System Health State
  // ----------------------------------------------------------

  const [systemHealth, setSystemHealth] =
    useState<Health | null>(null);

  useEffect(() => {
    let active = true;

    const loadSystemHealth = async () => {
      try {
        const response = await dashboardApi.systemHealth();

        if (active) {
          setSystemHealth(response as Health);
        }
      } catch (error) {
        console.error(
          "Unable to load system health:",
          error,
        );
      }
    };

    void loadSystemHealth();

    return () => {
      active = false;
    };
  }, []);

  // ----------------------------------------------------------
  // Health Dropdown Items
  // ----------------------------------------------------------

  const healthItems: HealthItem[] = [
    {
      label: "Database",
      value: systemHealth?.database ?? "Checking...",
    },
    {
      label: "Cache",
      value: systemHealth?.cache ?? "Checking...",
    },
    {
      label: "Django",
      value: systemHealth?.django_version ?? "Checking...",
    },
    {
      label: "Python",
      value: systemHealth?.python_version ?? "Checking...",
    },
  ];

  // ----------------------------------------------------------
  // Breadcrumbs
  // ----------------------------------------------------------

  const breadcrumb = useMemo(
    () =>
      location.pathname
        .split("/")
        .filter(Boolean)
        .map((part, index, parts) => ({
          label:
            titleMap[part] ??
            part
              .replace(/[-_]/g, " ")
              .replace(/\b\w/g, (char) =>
                char.toUpperCase(),
              ),
          path: `/${parts
            .slice(0, index + 1)
            .join("/")}`,
        })),
    [location.pathname],
  );

  // ----------------------------------------------------------
  // Permission-Based Navigation
  // ----------------------------------------------------------

  const visibleGroups = groups
    .map((group) => ({
      ...group,
      items: group.items.filter(
        (item) =>
          !item.permission ||
          hasPermission(item.permission),
      ),
    }))
    .filter((group) => group.items.length > 0);

  // ----------------------------------------------------------
  // Helpers
  // ----------------------------------------------------------

  const closeMobile = () => {
    setMobileOpen(false);
  };

  // ----------------------------------------------------------
  // Render
  // ----------------------------------------------------------

  return (
    <div className="app-shell">

      {/* ======================================================
          Mobile Sidebar Overlay
      ====================================================== */}

      <div
        className={`sidebar-overlay ${
          mobileOpen ? "is-open" : ""
        }`}
        onClick={closeMobile}
        aria-hidden="true"
      />

      {/* ======================================================
          Sidebar
      ====================================================== */}

      <aside
        className={`sidebar ${
          mobileOpen ? "is-open" : ""
        }`}
        aria-label="Primary navigation"
      >
        <div className="sidebar-brand">

          <div className="brand-mark" aria-hidden="true">
            S
          </div>

          <div>
            <strong>School SMS</strong>
            <span>Management System</span>
          </div>

          <button
            className="mobile-close"
            type="button"
            onClick={closeMobile}
            aria-label="Close navigation"
          >
            ×
          </button>

        </div>

        <nav className="sidebar-nav">

          {visibleGroups.map((group) => (
            <div
              className="nav-group"
              key={group.label}
            >
              <div className="nav-group-label">
                {group.label}
              </div>

              {group.items.map((item) => (
                <NavLink
                  key={item.path}
                  to={item.path}
                  end={item.path === ROUTES.dashboard}
                  onClick={closeMobile}
                  className={({ isActive }) =>
                    isActive
                      ? "nav-link active"
                      : "nav-link"
                  }
                >
                  <span
                    className="nav-dot"
                    aria-hidden="true"
                  />

                  {item.label}
                </NavLink>
              ))}
            </div>
          ))}

          {/* Administration */}

          {(isAdmin ||
            hasPermission(PERMISSIONS.USERS)) && (
            <div className="nav-group">

              <div className="nav-group-label">
                Administration
              </div>

              <NavLink
                to={ROUTES.users}
                onClick={closeMobile}
                className={({ isActive }) =>
                  isActive
                    ? "nav-link active"
                    : "nav-link"
                }
              >
                <span className="nav-dot" />
                Users
              </NavLink>

              <NavLink
                to={ROUTES.settings}
                onClick={closeMobile}
                className={({ isActive }) =>
                  isActive
                    ? "nav-link active"
                    : "nav-link"
                }
              >
                <span className="nav-dot" />
                Settings
              </NavLink>

            </div>
          )}

        </nav>
      </aside>

      {/* ======================================================
          Main Area
      ====================================================== */}

      <div className="main-area">

        {/* ====================================================
            Topbar
        ==================================================== */}

        <header className="topbar">

          <div className="topbar-left">

            <button
              className="mobile-menu"
              type="button"
              onClick={() => setMobileOpen(true)}
              aria-label="Open navigation"
            >
              ☰
            </button>

            <div className="topbar-title">
              <strong>School Management System</strong>
              <span>Administration Portal</span>
            </div>

          </div>

          {/* Topbar Actions */}

          <div className="topbar-actions">

            {/* System Health Dropdown */}

            <HealthMenu
              status={systemHealth?.status}
              items={healthItems}
            />

            {/* Notifications */}

            <NavLink
              className="icon-link"
              to={ROUTES.notifications}
              aria-label="Notifications"
              title="Notifications"
            >
              🔔
            </NavLink>

            {/* Profile Menu */}

            <div className="profile-menu">

              <button
                className="profile-trigger"
                type="button"
                onClick={() =>
                  setProfileOpen((value) => !value)
                }
                aria-expanded={profileOpen}
              >
                <span className="avatar">
                  {getInitials(user)}
                </span>

                <span className="profile-name">
                  {user?.first_name ||
                    user?.username ||
                    "User"}
                </span>

                <span aria-hidden="true">⌄</span>
              </button>

              {profileOpen && (
                <div className="profile-dropdown">

                  <div className="profile-summary">

                    <span className="avatar large">
                      {getInitials(user)}
                    </span>

                    <div>
                      <strong>
                        {`${user?.first_name ?? ""} ${
                          user?.last_name ?? ""
                        }`.trim() ||
                          user?.username}
                      </strong>

                      <small>
                        {user?.email || "No email"}
                      </small>
                    </div>

                  </div>

                  <NavLink
                    to="/profile"
                    onClick={() => setProfileOpen(false)}
                  >
                    Profile
                  </NavLink>

                  <NavLink
                    to="/change-password"
                    onClick={() => setProfileOpen(false)}
                  >
                    Change password
                  </NavLink>

                  <button
                    type="button"
                    onClick={() => void logout()}
                  >
                    Sign out
                  </button>

                </div>
              )}

            </div>

          </div>
        </header>

        {/* ====================================================
            Breadcrumb Bar
        ==================================================== */}

        <div className="breadcrumb-bar">

          <nav aria-label="Breadcrumb">

            <NavLink to={ROUTES.dashboard}>
              Home
            </NavLink>

            {breadcrumb
              .filter(
                (item) =>
                  item.path !== ROUTES.dashboard,
              )
              .map((item) => (
                <span key={item.path}>
                  <span aria-hidden="true">/</span>
                  {item.label}
                </span>
              ))}

          </nav>

          {user?.email_verified === false && (
            <NavLink
              className="verification-banner"
              to={ROUTES.verifyEmail}
            >
              Verify your email address
            </NavLink>
          )}

        </div>

        {/* ====================================================
            Page Content
        ==================================================== */}

        <main className="page-content">
          <Outlet />
        </main>

        {/* ====================================================
            Footer
        ==================================================== */}

        <footer className="app-footer">
          School Management System
          <span>•</span>
          Administration Portal
        </footer>

      </div>
    </div>
  );
}
