import {
  useCallback,
  useEffect,
  useMemo,
  useState,
} from "react";
import { reportApi } from "../../api/services/reportApi";
import { useAuthorization } from "../../hooks/useAuthorization";
import { PERMISSIONS } from "../../constants/permissions";

type ReportKey =
  | "analytics"
  | "activity"
  | "logins"
  | "sessions"
  | "notifications"
  | "roles"
  | "charts";

type ReportObject = Record<string, unknown>;

const REPORTS: Array<{
  key: ReportKey;
  label: string;
  description: string;
}> = [
  {
    key: "analytics",
    label: "System Analytics",
    description:
      "Live system-level analytics exposed by Django.",
  },
  {
    key: "activity",
    label: "User Activity",
    description:
      "User activity records from the reports API.",
  },
  {
    key: "logins",
    label: "Login Report",
    description:
      "Login-attempt reporting from the backend.",
  },
  {
    key: "sessions",
    label: "Session Report",
    description:
      "User-session reporting from the backend.",
  },
  {
    key: "notifications",
    label: "Notification Report",
    description:
      "Notification reporting from the backend.",
  },
  {
    key: "roles",
    label: "Role Distribution",
    description:
      "Role distribution returned by Django.",
  },
  {
    key: "charts",
    label: "Charts",
    description:
      "Daily logins, notifications and audit-action chart data.",
  },
];

function asObject(value: unknown): ReportObject {
  return value &&
    typeof value === "object" &&
    !Array.isArray(value)
    ? (value as ReportObject)
    : {};
}

function asRows(value: unknown): ReportObject[] {
  if (Array.isArray(value)) {
    return value
      .filter(
        (item) =>
          item &&
          typeof item === "object",
      )
      .map((item) => item as ReportObject);
  }

  const object = asObject(value);
  const results = object.results;

  if (Array.isArray(results)) {
    return results
      .filter(
        (item) =>
          item &&
          typeof item === "object",
      )
      .map((item) => item as ReportObject);
  }

  return [];
}

function displayValue(value: unknown): string {
  if (
    value === null ||
    value === undefined ||
    value === ""
  ) {
    return "—";
  }

  if (typeof value === "object") {
    return JSON.stringify(value);
  }

  return String(value);
}

function numericEntries(
  value: unknown,
): Array<[string, number]> {
  return Object.entries(asObject(value)).filter(
    ([, item]) => typeof item === "number",
  ) as Array<[string, number]>;
}

function ReportTable({
  value,
}: {
  value: unknown;
}) {
  const rows = asRows(value);

  if (!rows.length) {
    return null;
  }

  const columns = Array.from(
    new Set(
      rows.flatMap((row) =>
        Object.keys(row),
      ),
    ),
  ).slice(0, 8);

  return (
    <div className="table-wrap">
      <table className="data-table">
        <thead>
          <tr>
            {columns.map((column) => (
              <th key={column}>
                {column.replace(/_/g, " ")}
              </th>
            ))}
          </tr>
        </thead>

        <tbody>
          {rows
            .slice(0, 50)
            .map((row, index) => (
              <tr
                key={String(
                  row.id ??
                    row.pk ??
                    index,
                )}
              >
                {columns.map((column) => (
                  <td key={column}>
                    {displayValue(
                      row[column],
                    )}
                  </td>
                ))}
              </tr>
            ))}
        </tbody>
      </table>
    </div>
  );
}

function MetricCards({
  value,
}: {
  value: unknown;
}) {
  const metrics = numericEntries(value).slice(
    0,
    8,
  );

  if (!metrics.length) {
    return null;
  }

  return (
    <div className="stats-grid">
      {metrics.map(([key, number]) => (
        <article
          className="stat-card"
          key={key}
        >
          <span>
            {key.replace(/_/g, " ")}
          </span>

          <strong>
            {number.toLocaleString()}
          </strong>
        </article>
      ))}
    </div>
  );
}

function Distribution({
  value,
}: {
  value: unknown;
}) {
  const entries = numericEntries(value)
    .filter(
      ([, number]) =>
        Number.isFinite(number) &&
        number >= 0,
    )
    .slice(0, 12);

  if (!entries.length) {
    return null;
  }

  const max = Math.max(
    ...entries.map(([, number]) => number),
    1,
  );

  return (
    <div className="report-distribution">
      {entries.map(([key, number]) => (
        <div
          className="distribution-row"
          key={key}
        >
          <div className="distribution-label">
            <span>
              {key.replace(/_/g, " ")}
            </span>

            <strong>
              {number.toLocaleString()}
            </strong>
          </div>

          <div className="distribution-track">
            <span
              style={{
                width: `${Math.max(
                  2,
                  (number / max) * 100,
                )}%`,
              }}
            />
          </div>
        </div>
      ))}
    </div>
  );
}

function ReportSection({
  title,
  value,
}: {
  title: string;
  value: unknown;
}) {
  const object = asObject(value);

  const primitiveEntries = Object.entries(
    object,
  ).filter(
    ([, item]) =>
      typeof item !== "number" &&
      !Array.isArray(item) &&
      (item === null ||
        typeof item !== "object"),
  );

  return (
    <section className="panel report-section">
      <div className="section-header">
        <div>
          <h2>{title}</h2>
          <p>
            Values are rendered from the
            current Django response.
          </p>
        </div>
      </div>

      <MetricCards value={value} />

      <Distribution value={value} />

      <ReportTable value={value} />

      {!Object.keys(object).length &&
        !asRows(value).length && (
          <div className="empty-state">
            No report data was returned.
          </div>
        )}

      {primitiveEntries.length > 0 && (
        <div className="report-facts">
          {primitiveEntries.map(
            ([key, item]) => (
              <div key={key}>
                <span>
                  {key.replace(/_/g, " ")}
                </span>

                <strong>
                  {displayValue(item)}
                </strong>
              </div>
            ),
          )}
        </div>
      )}
    </section>
  );
}

export default function ReportsDashboardPage() {
  const { hasPermission } =
    useAuthorization();

  const [active, setActive] =
    useState<ReportKey>("analytics");

  const [data, setData] = useState<
    Record<string, unknown>
  >({});

  const [loading, setLoading] =
    useState(false);

  const [error, setError] =
    useState<string | null>(null);

  const load = useCallback(async () => {
    if (
      !hasPermission(
        PERMISSIONS.REPORTS,
      )
    ) {
      return;
    }

    setLoading(true);
    setError(null);

    try {
      let result: unknown;

      if (active === "analytics") {
        result =
          await reportApi.systemAnalytics();
      } else if (active === "activity") {
        result =
          await reportApi.userActivity();
      } else if (active === "logins") {
        result =
          await reportApi.loginReport();
      } else if (active === "sessions") {
        result =
          await reportApi.sessionReport();
      } else if (
        active === "notifications"
      ) {
        result =
          await reportApi.notificationReport();
      } else if (active === "roles") {
        result =
          await reportApi.roleDistribution();
      } else {
        result = await Promise.all([
          reportApi.dailyLogins(),
          reportApi.notificationsChart(),
          reportApi.auditActionsChart(),
        ]);
      }

      setData((previous) => ({
        ...previous,
        [active]: result,
      }));
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to load the report.",
      );
    } finally {
      setLoading(false);
    }
  }, [active, hasPermission]);

  useEffect(() => {
    // Backend report loading intentionally updates component state.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void load();
  }, [load]);

  const selected = useMemo(
    () =>
      REPORTS.find(
        (report) => report.key === active,
      ) ?? REPORTS[0],
    [active],
  );

  if (
    !hasPermission(
      PERMISSIONS.REPORTS,
    )
  ) {
    return (
      <div className="empty-state">
        You do not have permission to
        view reports.
      </div>
    );
  }

  const renderContent = () => {
    if (active === "charts") {
      const chartValues =
        data.charts as unknown[] | undefined;

      return (
        <div className="report-grid">
          {[
            "Daily Logins",
            "Notifications",
            "Audit Actions",
          ].map((title, index) => (
            <ReportSection
              key={title}
              title={title}
              value={chartValues?.[index]}
            />
          ))}
        </div>
      );
    }

    return (
      <ReportSection
        title={selected.label}
        value={data[active]}
      />
    );
  };

  return (
    <section>
      <div className="page-header">
        <div>
          <h1>
            Reports & Analytics
          </h1>

          <p>
            Live reporting composed only
            from capabilities exposed by
            the Django backend.
          </p>
        </div>

        <button
          className="button secondary"
          onClick={() => void load()}
          disabled={loading}
        >
          {loading
            ? "Refreshing…"
            : "Refresh"}
        </button>
      </div>

      <div
        className="report-tabs"
        role="tablist"
        aria-label="Reports"
      >
        {REPORTS.map((report) => (
          <button
            key={report.key}
            className={
              active === report.key
                ? "report-tab active"
                : "report-tab"
            }
            onClick={() =>
              setActive(report.key)
            }
            role="tab"
            aria-selected={
              active === report.key
            }
          >
            {report.label}
          </button>
        ))}
      </div>

      <div className="report-intro">
        <strong>
          {selected.label}
        </strong>

        <span>
          {selected.description}
        </span>
      </div>

      {error && (
        <div
          className="error-banner"
          role="alert"
        >
          {error}
        </div>
      )}

      {loading && !data[active] ? (
        <div className="loading-state">
          Loading report…
        </div>
      ) : (
        renderContent()
      )}
    </section>
  );
}