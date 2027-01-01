
import { useCallback, useEffect, useMemo, useState } from "react";
import { apiClient } from "../../../api/axios";
import { normalizeApiError } from "../../../api/error";
import { coreActionsApi } from "../../../api/services/coreApi";
import LoadingState from "../../../components/common/LoadingState";
import ErrorState from "../../../components/common/ErrorState";
import EmptyState from "../../../components/common/EmptyState";

export type CoreResource =
  | "users"
  | "roles"
  | "permissions"
  | "user-roles"
  | "role-permissions"
  | "user-sessions"
  | "login-attempts"
  | "audit-logs";

const titles: Record<CoreResource, string> = {
  users: "Users",
  roles: "Roles",
  permissions: "Permissions",
  "user-roles": "User Roles",
  "role-permissions": "Role Permissions",
  "user-sessions": "User Sessions",
  "login-attempts": "Login Attempts",
  "audit-logs": "Audit Logs",
};

const desc: Record<CoreResource, string> = {
  users: "Manage application users and account state.",
  roles: "View and manage backend-defined roles.",
  permissions: "View permissions exposed by Django.",
  "user-roles": "Manage user-to-role assignments.",
  "role-permissions": "Manage role-to-permission assignments.",
  "user-sessions": "Review user sessions.",
  "login-attempts": "Review authentication attempts.",
  "audit-logs": "Review backend audit events.",
};

type Meta = {
  type?: string;
  label?: string;
  required?: boolean;
  read_only?: boolean;
  choices?: {
    value: string | number | boolean;
    display_name: string;
  }[];
  default?: unknown;
};

const rowsOf = (d: unknown): Record<string, unknown>[] =>
  Array.isArray(d)
    ? d
    : d &&
        typeof d === "object" &&
        Array.isArray((d as { results?: unknown }).results)
      ? (d as { results: Record<string, unknown>[] }).results
      : [];

const idOf = (r: Record<string, unknown>) =>
  r.id ??
  r.user_id ??
  r.role_id ??
  r.permission_id ??
  r.user_role_id ??
  r.role_permission_id ??
  r.session_id ??
  r.login_attempt_id ??
  r.audit_log_id;

const show = (v: unknown) =>
  v === null || v === undefined || v === ""
    ? "—"
    : typeof v === "object"
      ? JSON.stringify(v)
      : String(v);

const isFileField = (key: string, meta: Meta) =>
  key === "profile_photo" ||
  ["file", "image", "image upload"].includes(
    String(meta.type ?? "").toLowerCase(),
  );

export default function CoreResourceManager({
  resource,
}: {
  resource: CoreResource;
}) {
  const endpoint = `${resource}/`;
  const title = titles[resource];

  const [rows, setRows] = useState<Record<string, unknown>[]>([]);
  const [schema, setSchema] = useState<Record<string, Meta>>({});
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [editing, setEditing] =
    useState<Record<string, unknown> | null>(null);
  const [form, setForm] = useState<Record<string, unknown>>({});

  const load = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const r = await apiClient.get(endpoint, {
        params: search ? { search } : undefined,
      });

      setRows(rowsOf(r.data));
    } catch (e) {
      setError(normalizeApiError(e).message);
    } finally {
      setLoading(false);
    }
  }, [endpoint, search]);

  useEffect(() => {
    void load();
  }, [load]);

  useEffect(() => {
    void apiClient
      .options(endpoint)
      .then((r) => {
        const actions = r.data?.actions;

        setSchema(
          (actions?.POST ??
            actions?.PUT ??
            actions?.PATCH ??
            {}) as Record<string, Meta>,
        );
      })
      .catch(() => setSchema({}));
  }, [endpoint]);

  const writable = useMemo(
    () =>
      Object.entries(schema).filter(([key, meta]) => {
        if (meta.read_only) return false;

        // These relationships are managed separately.
        if (
          resource === "users" &&
          ["groups", "user_permissions"].includes(key)
        ) {
          return false;
        }

        return true;
      }),
    [schema, resource],
  );

  const cols = useMemo(
    () =>
      rows.length
        ? Object.keys(rows[0])
            .filter(
              (k) => !/[Pp]assword|token|access|refresh/.test(k),
            )
            .slice(0, 8)
        : [],
    [rows],
  );

  const open = (row?: Record<string, unknown>) => {
    const values: Record<string, unknown> = {};

    writable.forEach(([key, meta]) => {
      values[key] = isFileField(key, meta)
        ? ""
        : row?.[key] ??
          meta.default ??
          (meta.type === "boolean" ? false : "");
    });

    setEditing(row ?? {});
    setForm(values);
    setError("");
    setNotice("");
  };

  const save = async () => {
    if (saving) return;

    setSaving(true);
    setError("");

    try {
      const id = editing && idOf(editing);
      const isEditing = editing !== null && id !== undefined;

      const password = String(form.password ?? "");

      if (password && password.length < 8) {
        setError("Password must contain at least 8 characters.");
        return;
      }

      const payload: Record<string, unknown> = { ...form };

      // Password must not be submitted when empty.
      if (!password) {
        delete payload.password;
      }

      // Do not send Django's group and permission relations here.
      if (resource === "users") {
        delete payload.groups;
        delete payload.user_permissions;
      }

      // Remove empty optional values.
      Object.keys(payload).forEach((key) => {
        if (
          payload[key] === null ||
          payload[key] === undefined ||
          payload[key] === ""
        ) {
          delete payload[key];
        }
      });

      const hasFile = Object.values(payload).some(
        (value) =>
          typeof File !== "undefined" && value instanceof File,
      );

      if (hasFile) {
        const formData = new FormData();

        Object.entries(payload).forEach(([key, value]) => {
          if (
            value === null ||
            value === undefined ||
            value === ""
          ) {
            return;
          }

          if (typeof File !== "undefined" && value instanceof File) {
            formData.append(key, value);
          } else if (typeof value === "boolean") {
            formData.append(key, String(value));
          } else if (Array.isArray(value)) {
            value.forEach((item) =>
              formData.append(key, String(item)),
            );
          } else {
            formData.append(key, String(value));
          }
        });

        const config = {
          headers: {
            "Content-Type": false as const,
          },
          transformRequest: [(data: unknown) => data],
        };

        if (isEditing) {
          await apiClient.patch(
            `${endpoint}${id}/`,
            formData,
            config,
          );
        } else {
          await apiClient.post(endpoint, formData, config);
        }
      } else {
        if (isEditing) {
          await apiClient.patch(`${endpoint}${id}/`, payload);
        } else {
          await apiClient.post(endpoint, payload);
        }
      }

      setEditing(null);
      setForm({});
      setNotice("Saved successfully.");

      await load();
    } catch (e) {
      setError(normalizeApiError(e).message);
    } finally {
      setSaving(false);
    }
  };

  const remove = async (r: Record<string, unknown>) => {
    const id = idOf(r);

    if (
      id === undefined ||
      !confirm(`Delete this ${title.slice(0, -1).toLowerCase()}?`)
    ) {
      return;
    }

    try {
      await apiClient.delete(`${endpoint}${id}/`);
      setNotice("Deleted successfully.");
      await load();
    } catch (e) {
      setError(normalizeApiError(e).message);
    }
  };

  const userAction = async (
    action: "lock" | "unlock" | "reset",
    r: Record<string, unknown>,
  ) => {
    const id = idOf(r);

    if (id === undefined) return;

    try {
      if (action === "lock") {
        await coreActionsApi.lockUser(id as string | number);
      }

      if (action === "unlock") {
        await coreActionsApi.unlockUser(id as string | number);
      }

      if (action === "reset") {
        await coreActionsApi.resetUserPassword(id as string | number);
      }

      setNotice(
        action === "reset"
          ? "Password reset completed."
          : `User ${action}ed.`,
      );

      await load();
    } catch (e) {
      setError(normalizeApiError(e).message);
    }
  };

  const input = (key: string, meta: Meta) => {
    if (isFileField(key, meta)) {
      const currentFile = form[key];

      return (
        <div>
          <input
            type="file"
            accept="image/*"
            required={Boolean(meta.required && !idOf(editing ?? {}))}
            onChange={(e) => {
              const file = e.target.files?.[0];

              setForm((values) => ({
                ...values,
                [key]: file ?? "",
              }));
            }}
          />

          {idOf(editing ?? {}) !== undefined && !currentFile && (
            <small>
              Leave empty to keep the existing file.
            </small>
          )}

          {currentFile instanceof File && (
            <small>Selected: {currentFile.name}</small>
          )}
        </div>
      );
    }

    if (meta.choices) {
      return (
        <select
          required={meta.required}
          value={String(form[key] ?? "")}
          onChange={(e) =>
            setForm((values) => ({
              ...values,
              [key]: e.target.value,
            }))
          }
        >
          <option value="">Select...</option>

          {meta.choices.map((choice) => (
            <option
              key={String(choice.value)}
              value={String(choice.value)}
            >
              {choice.display_name}
            </option>
          ))}
        </select>
      );
    }

    if (meta.type === "boolean") {
      return (
        <input
          type="checkbox"
          checked={Boolean(form[key])}
          onChange={(e) =>
            setForm((values) => ({
              ...values,
              [key]: e.target.checked,
            }))
          }
        />
      );
    }

    if (key === "password") {
      return (
        <input
          type="password"
          autoComplete="new-password"
          minLength={8}
          required={Boolean(meta.required && !idOf(editing ?? {}))}
          value={String(form[key] ?? "")}
          placeholder="Minimum 8 characters"
          onChange={(e) =>
            setForm((values) => ({
              ...values,
              [key]: e.target.value,
            }))
          }
        />
      );
    }

    const inputType =
      meta.type === "integer" || meta.type === "number"
        ? "number"
        : meta.type === "date"
          ? "date"
          : meta.type === "datetime"
            ? "datetime-local"
            : "text";

    return (
      <input
        type={inputType}
        required={meta.required}
        value={String(form[key] ?? "")}
        onChange={(e) =>
          setForm((values) => ({
            ...values,
            [key]: e.target.value,
          }))
        }
      />
    );
  };

  return (
    <section>
      <div className="page-header">
        <div>
          <h1>{title}</h1>
          <p>{desc[resource]}</p>
        </div>

        {writable.length > 0 && (
          <button className="btn btn-primary" onClick={() => open()}>
            Add {title.slice(0, -1)}
          </button>
        )}
      </div>

      <div className="table-card" style={{ marginBottom: 16 }}>
        <label>
          Search
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder={`Search ${title.toLowerCase()}...`}
          />
        </label>
      </div>

      {notice && <div className="success-message">{notice}</div>}

      {error && <ErrorState message={error} />}

      {loading ? (
        <LoadingState />
      ) : !rows.length ? (
        <EmptyState message={`No ${title.toLowerCase()} found.`} />
      ) : (
        <div className="table-card table-responsive">
          <table>
            <thead>
              <tr>
                {cols.map((column) => (
                  <th key={column}>
                    {column.replaceAll("_", " ")}
                  </th>
                ))}
                <th>Actions</th>
              </tr>
            </thead>

            <tbody>
              {rows.map((row, index) => (
                <tr key={String(idOf(row) ?? index)}>
                  {cols.map((column) => (
                    <td key={column}>{show(row[column])}</td>
                  ))}

                  <td>
                    {writable.length > 0 && (
                      <>
                        <button
                          className="btn btn-secondary"
                          onClick={() => open(row)}
                        >
                          Edit
                        </button>{" "}
                        <button
                          className="btn btn-secondary"
                          onClick={() => void remove(row)}
                        >
                          Delete
                        </button>
                      </>
                    )}

                    {resource === "users" && (
                      <>
                        <button
                          className="btn btn-secondary"
                          onClick={() =>
                            void userAction(
                              row.is_active === false
                                ? "unlock"
                                : "lock",
                              row,
                            )
                          }
                        >
                          {row.is_active === false ? "Unlock" : "Lock"}
                        </button>{" "}
                        <button
                          className="btn btn-secondary"
                          onClick={() => void userAction("reset", row)}
                        >
                          Reset Password
                        </button>
                      </>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {editing !== null && writable.length > 0 && (
        <div className="modal-backdrop">
          <div className="modal-card">
            <div className="page-header">
              <h2>
                {idOf(editing)
                  ? `Edit ${title.slice(0, -1)}`
                  : `Add ${title.slice(0, -1)}`}
              </h2>

              <button
                className="btn btn-secondary"
                onClick={() => setEditing(null)}
              >
                Close
              </button>
            </div>

            <div className="form-grid">
              {writable.map(([key, meta]) => (
                <label key={key}>
                  {meta.label ?? key.replaceAll("_", " ")}
                  {meta.required ? " *" : ""}
                  {input(key, meta)}
                </label>
              ))}
            </div>

            <div className="form-actions">
              <button
                className="btn btn-primary"
                disabled={saving}
                onClick={() => void save()}
              >
                {saving ? "Saving..." : "Save"}
              </button>
            </div>
          </div>
        </div>
      )}
    </section>
  );
}
