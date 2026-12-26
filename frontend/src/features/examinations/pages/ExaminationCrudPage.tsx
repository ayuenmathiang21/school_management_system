import { useEffect, useMemo, useState } from "react";
import type { FormEvent } from "react";
import { apiClient } from "../../../api/axios";
import { normalizeApiError } from "../../../api/error";
import PermissionGate from "../../../components/auth/PermissionGate";
import { PERMISSIONS } from "../../../constants/permissions";
import LoadingState from "../../../components/common/LoadingState";
import EmptyState from "../../../components/common/EmptyState";
import ErrorState from "../../../components/common/ErrorState";

type Field = {
  key: string;
  label: string;
  type?:
    | "text"
    | "number"
    | "date"
    | "datetime-local"
    | "time"
    | "textarea"
    | "checkbox"
    | "select";
  required?: boolean;
  options?: {
    value: string;
    label: string;
  }[];
};

type Row = Record<string, unknown>;

type Config = {
  title: string;
  description: string;
  endpoint: string;
  fields: Field[];
  filters?: Field[];
  readOnly?: boolean;
  action?: "publish" | "unpublish";
};

const PAGE_SIZE = 20;

function idOf(row: Row): string {
  const key = Object.keys(row).find(
    (item) => item.endsWith("_id") || item === "id",
  );

  if (!key || row[key] === null || row[key] === undefined) {
    return "";
  }

  return String(row[key]);
}

function labelOf(value: unknown): string {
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

function rowsOf(
  data: unknown,
): { rows: Row[]; count: number } {
  if (Array.isArray(data)) {
    return {
      rows: data as Row[],
      count: data.length,
    };
  }

  const d = data as {
    results?: Row[];
    count?: number;
  };

  return {
    rows: d.results ?? [],
    count: d.count ?? d.results?.length ?? 0,
  };
}

export default function ExaminationCrudPage({
  config,
}: {
  config: Config;
}) {
  const [rows, setRows] = useState<Row[]>([]);
  const [count, setCount] = useState(0);
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState("");
  const [filters, setFilters] = useState<
    Record<string, string>
  >({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [editing, setEditing] = useState<Row | null>(
    null,
  );
  const [form, setForm] = useState<
    Record<string, unknown>
  >({});
  const [saving, setSaving] = useState(false);
  const [busy, setBusy] = useState("");

  /*
   * Data loading effect.
   *
   * We perform the asynchronous operation inside the
   * effect and update state only after the request returns.
   */
  useEffect(() => {
    let cancelled = false;

    const fetchExaminations = async () => {
      setLoading(true);
      setError("");

      const params: Record<string, unknown> = {
        page,
        page_size: PAGE_SIZE,
        ...filters,
      };

      if (search) {
        params.search = search;
      }

      try {
        const response = await apiClient.get(
          config.endpoint,
          { params },
        );

        if (cancelled) {
          return;
        }

        const data = rowsOf(response.data);

        setRows(data.rows);
        setCount(data.count);
      } catch (err) {
        if (!cancelled) {
          setError(normalizeApiError(err).message);
          setRows([]);
          setCount(0);
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    };

    void fetchExaminations();

    return () => {
      cancelled = true;
    };
  }, [config.endpoint, page, search, filters]);

  /*
   * Manual reload for CRUD actions.
   */
  const reload = async () => {
    setLoading(true);
    setError("");

    const params: Record<string, unknown> = {
      page,
      page_size: PAGE_SIZE,
      ...filters,
    };

    if (search) {
      params.search = search;
    }

    try {
      const response = await apiClient.get(
        config.endpoint,
        { params },
      );

      const data = rowsOf(response.data);

      setRows(data.rows);
      setCount(data.count);
    } catch (err) {
      setError(normalizeApiError(err).message);
    } finally {
      setLoading(false);
    }
  };

  const columns = useMemo(() => {
    const preferred = config.fields.map(
      (field) => field.key,
    );

    const keys = rows.length
      ? Object.keys(rows[0])
      : [];

    return [
      ...preferred.filter((key) =>
        keys.includes(key),
      ),
      ...keys.filter(
        (key) => !preferred.includes(key),
      ),
    ].slice(0, 8);
  }, [rows, config.fields]);

  const open = (row?: Row) => {
    const base: Record<string, unknown> = {};

    config.fields.forEach((field) => {
      base[field.key] =
        row?.[field.key] ??
        (field.type === "checkbox" ? false : "");
    });

    setForm(base);
    setEditing(row ?? {});
    setError("");
    setNotice("");
  };

  const save = async (event: FormEvent) => {
    event.preventDefault();

    setSaving(true);
    setError("");

    try {
      const id =
        editing && Object.keys(editing).length
          ? idOf(editing)
          : "";

      if (id) {
        await apiClient.put(
          `${config.endpoint}${encodeURIComponent(id)}/`,
          form,
        );
      } else {
        await apiClient.post(
          config.endpoint,
          form,
        );
      }

      setEditing(null);

      setNotice(
        id
          ? "Record updated successfully."
          : "Record created successfully.",
      );

      await reload();
    } catch (err) {
      setError(normalizeApiError(err).message);
    } finally {
      setSaving(false);
    }
  };

  const remove = async (row: Row) => {
    const id = idOf(row);

    if (
      !id ||
      !window.confirm(
        `Delete this ${config.title.toLowerCase()} record?`,
      )
    ) {
      return;
    }

    setBusy(id);
    setError("");

    try {
      await apiClient.delete(
        `${config.endpoint}${encodeURIComponent(id)}/`,
      );

      setNotice("Record deleted successfully.");

      await reload();
    } catch (err) {
      setError(normalizeApiError(err).message);
    } finally {
      setBusy("");
    }
  };

  const publish = async (
    row: Row,
    shouldPublish: boolean,
  ) => {
    const id = idOf(row);

    if (!id) {
      return;
    }

    setBusy(id);
    setError("");

    try {
      await apiClient.post(
        `result-publications/${encodeURIComponent(id)}/${
          shouldPublish ? "publish" : "unpublish"
        }/`,
      );

      setNotice(
        shouldPublish
          ? "Results published successfully."
          : "Results unpublished successfully.",
      );

      await reload();
    } catch (err) {
      setError(normalizeApiError(err).message);
    } finally {
      setBusy("");
    }
  };

  const pages = Math.max(
    1,
    Math.ceil(count / PAGE_SIZE),
  );

  return (
    <section>
      <div className="page-header">
        <div>
          <h1>{config.title}</h1>
          <p>{config.description}</p>
        </div>

        {!config.readOnly && (
          <PermissionGate
            permissions={[
              PERMISSIONS.EXAMINATIONS,
            ]}
          >
            <button
              className="btn btn-primary"
              onClick={() => open()}
            >
              Add{" "}
              {config.title.replace(/s$/i, "")}
            </button>
          </PermissionGate>
        )}
      </div>

      <form
        className="filter-panel"
        onSubmit={(event) => {
          event.preventDefault();
          setPage(1);
        }}
      >
        <input
          aria-label={`Search ${config.title}`}
          placeholder={`Search ${config.title.toLowerCase()}...`}
          value={search}
          onChange={(event) => {
            setSearch(event.target.value);
            setPage(1);
          }}
        />

        {config.filters?.map((field) =>
          field.type === "select" ? (
            <select
              key={field.key}
              aria-label={field.label}
              value={filters[field.key] ?? ""}
              onChange={(event) => {
                setFilters((current) => ({
                  ...current,
                  [field.key]:
                    event.target.value,
                }));
                setPage(1);
              }}
            >
              <option value="">
                All {field.label}
              </option>

              {field.options?.map((option) => (
                <option
                  key={option.value}
                  value={option.value}
                >
                  {option.label}
                </option>
              ))}
            </select>
          ) : (
            <input
              key={field.key}
              type={field.type ?? "text"}
              aria-label={field.label}
              placeholder={field.label}
              value={filters[field.key] ?? ""}
              onChange={(event) =>
                setFilters((current) => ({
                  ...current,
                  [field.key]:
                    event.target.value,
                }))
              }
            />
          ),
        )}

        <button
          type="button"
          className="btn btn-secondary"
          onClick={() => {
            setSearch("");
            setFilters({});
            setPage(1);
          }}
        >
          Clear
        </button>
      </form>

      {notice && (
        <div className="success-message" role="status">
          {notice}
        </div>
      )}

      {error && <ErrorState message={error} />}

      {loading ? (
        <LoadingState />
      ) : rows.length === 0 ? (
        <EmptyState
          message={`No ${config.title.toLowerCase()} found.`}
        />
      ) : (
        <div className="table-card">
          <table>
            <thead>
              <tr>
                {columns.map((column) => (
                  <th key={column}>
                    {column.replaceAll("_", " ")}
                  </th>
                ))}

                {!config.readOnly && (
                  <th>Actions</th>
                )}

                {config.action && (
                  <th>Publication</th>
                )}
              </tr>
            </thead>

            <tbody>
              {rows.map((row, index) => {
                const id =
                  idOf(row) || String(index);

                return (
                  <tr key={id}>
                    {columns.map((column) => (
                      <td key={column}>
                        {labelOf(row[column])}
                      </td>
                    ))}

                    {!config.readOnly && (
                      <td>
                        <PermissionGate
                          permissions={[
                            PERMISSIONS.EXAMINATIONS,
                          ]}
                        >
                          <button
                            className="table-action"
                            onClick={() =>
                              open(row)
                            }
                          >
                            Edit
                          </button>

                          <button
                            className="table-action danger-text"
                            disabled={busy === id}
                            onClick={() =>
                              void remove(row)
                            }
                          >
                            Delete
                          </button>
                        </PermissionGate>
                      </td>
                    )}

                    {config.action && (
                      <td>
                        <PermissionGate
                          permissions={[
                            PERMISSIONS.EXAMINATIONS,
                          ]}
                        >
                          {row.is_published ? (
                            <button
                              className="table-action"
                              disabled={
                                busy === id
                              }
                              onClick={() =>
                                void publish(
                                  row,
                                  false,
                                )
                              }
                            >
                              Unpublish
                            </button>
                          ) : (
                            <button
                              className="table-action"
                              disabled={
                                busy === id
                              }
                              onClick={() =>
                                void publish(
                                  row,
                                  true,
                                )
                              }
                            >
                              Publish
                            </button>
                          )}
                        </PermissionGate>
                      </td>
                    )}
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}

      <div className="pagination">
        <button
          disabled={page <= 1 || loading}
          onClick={() =>
            setPage((current) => current - 1)
          }
        >
          Previous
        </button>

        <span>
          Page {page} of {pages} · {count} records
        </span>

        <button
          disabled={
            page >= pages || loading
          }
          onClick={() =>
            setPage((current) => current + 1)
          }
        >
          Next
        </button>
      </div>

      {editing !== null && (
        <div
          className="modal-backdrop"
          role="presentation"
          onMouseDown={(event) => {
            if (
              event.currentTarget === event.target
            ) {
              setEditing(null);
            }
          }}
        >
          <div
            className="modal-card"
            role="dialog"
            aria-modal="true"
            aria-labelledby="examination-form-title"
          >
            <div className="page-header">
              <h2 id="examination-form-title">
                {Object.keys(editing).length
                  ? `Edit ${config.title}`
                  : `Add ${config.title}`}
              </h2>

              <button
                className="btn btn-secondary"
                type="button"
                onClick={() =>
                  setEditing(null)
                }
              >
                Close
              </button>
            </div>

            <form onSubmit={save}>
              <div className="form-grid">
                {config.fields.map((field) => (
                  <div
                    className="form-group"
                    key={field.key}
                  >
                    <label
                      htmlFor={`exam-${field.key}`}
                    >
                      {field.label}
                      {field.required
                        ? " *"
                        : ""}
                    </label>

                    {field.type ===
                    "textarea" ? (
                      <textarea
                        id={`exam-${field.key}`}
                        required={field.required}
                        value={String(
                          form[field.key] ?? "",
                        )}
                        onChange={(event) =>
                          setForm((current) => ({
                            ...current,
                            [field.key]:
                              event.target.value,
                          }))
                        }
                      />
                    ) : field.type ===
                      "select" ? (
                      <select
                        id={`exam-${field.key}`}
                        required={field.required}
                        value={String(
                          form[field.key] ?? "",
                        )}
                        onChange={(event) =>
                          setForm((current) => ({
                            ...current,
                            [field.key]:
                              event.target.value,
                          }))
                        }
                      >
                        <option value="">
                          Select...
                        </option>

                        {field.options?.map(
                          (option) => (
                            <option
                              key={
                                option.value
                              }
                              value={
                                option.value
                              }
                            >
                              {
                                option.label
                              }
                            </option>
                          ),
                        )}
                      </select>
                    ) : field.type ===
                      "checkbox" ? (
                      <input
                        id={`exam-${field.key}`}
                        type="checkbox"
                        checked={
                          form[field.key] ===
                          true
                        }
                        onChange={(event) =>
                          setForm((current) => ({
                            ...current,
                            [field.key]:
                              event.target
                                .checked,
                          }))
                        }
                      />
                    ) : (
                      <input
                        id={`exam-${field.key}`}
                        type={
                          field.type ?? "text"
                        }
                        required={field.required}
                        value={String(
                          form[field.key] ?? "",
                        )}
                        onChange={(event) =>
                          setForm((current) => ({
                            ...current,
                            [field.key]:
                              field.type ===
                              "number"
                                ? Number(
                                    event.target
                                      .value,
                                  )
                                : event.target
                                    .value,
                          }))
                        }
                      />
                    )}
                  </div>
                ))}
              </div>

              <div className="form-actions">
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={() =>
                    setEditing(null)
                  }
                >
                  Cancel
                </button>

                <button
                  className="btn btn-primary"
                  disabled={saving}
                >
                  {saving
                    ? "Saving..."
                    : "Save"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </section>
  );
}