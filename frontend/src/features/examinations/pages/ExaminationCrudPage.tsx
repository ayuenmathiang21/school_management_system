
import { useEffect, useMemo, useState } from "react";
import type { FormEvent } from "react";
import { apiClient } from "../../../api/axios";
import { normalizeApiError } from "../../../api/error";
import PermissionGate from "../../../components/auth/PermissionGate";
import { PERMISSIONS } from "../../../constants/permissions";
import LoadingState from "../../../components/common/LoadingState";
import EmptyState from "../../../components/common/EmptyState";
import ErrorState from "../../../components/common/ErrorState";

// ======================================================
// TYPES
// ======================================================

type Option = {
  value: string;
  label: string;
};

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
  options?: Option[];
  optionsEndpoint?: string;
  optionValue?: string;
  optionLabel?: string;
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

// ======================================================
// HELPERS
// ======================================================

function idOf(row: Row): string {
  const preferredKeys = [
    "exam_type_id",
    "exam_id",
    "exam_schedule_id",
    "grade_scale_id",
    "student_mark_id",
    "report_card_id",
    "publication_id",
  ];

  for (const key of preferredKeys) {
    if (row[key] !== undefined && row[key] !== null) {
      return String(row[key]);
    }
  }

  const key = Object.keys(row).find(
    (item) => item.endsWith("_id") || item === "id",
  );

  return key && row[key] !== null && row[key] !== undefined
    ? String(row[key])
    : "";
}

function labelOf(value: unknown): string {
  if (value === null || value === undefined || value === "") {
    return "—";
  }

  if (typeof value === "object") {
    const relation = value as Row;

    return String(
      relation.name ??
        relation.title ??
        relation.exam_name ??
        relation.subject_name ??
        relation.class_name ??
        relation.section_name ??
        relation.year_name ??
        relation.grade ??
        relation.room_number ??
        relation.student_name ??
        relation.teacher_name ??
        "—",
    );
  }

  return String(value);
}

function rowsOf(data: unknown): {
  rows: Row[];
  count: number;
} {
  if (Array.isArray(data)) {
    return {
      rows: data as Row[],
      count: data.length,
    };
  }

  if (!data || typeof data !== "object") {
    return { rows: [], count: 0 };
  }

  const response = data as {
    results?: unknown;
    count?: number;
  };

  const rows = Array.isArray(response.results)
    ? (response.results as Row[])
    : [];

  return {
    rows,
    count:
      typeof response.count === "number"
        ? response.count
        : rows.length,
  };
}

function getFieldValue(row: Row, field: Field): string {
  let value = row[field.key];

  if (value && typeof value === "object") {
    const relation = value as Row;

    value =
      (field.optionValue
        ? relation[field.optionValue]
        : undefined) ??
      Object.entries(relation).find(
        ([key]) => key.endsWith("_id"),
      )?.[1] ??
      relation.id ??
      "";
  }

  return value === null || value === undefined
    ? ""
    : String(value);
}

function getOptionLabel(
  row: Row,
  field: Field,
  value: string,
): string {
  const labelField = field.optionLabel;

  let label = labelField ? row[labelField] : undefined;

  if (label === null || label === undefined || label === "") {
    label =
      row.name ??
      row.title ??
      row.subject_name ??
      row.class_name ??
      row.section_name ??
      row.teacher_name ??
      row.full_name ??
      row.student_name ??
      row.year_name ??
      row.category_name ??
      row.exam_name ??
      row.term_name ??
      row.room_number ??
      row.grade ??
      value;
  }

  return String(label);
}

function getFieldKey(field: Field): string {
  return [
    field.key,
    field.optionsEndpoint ?? "",
    field.optionValue ?? "",
    field.optionLabel ?? "",
  ].join("|");
}

// ======================================================
// MAIN COMPONENT
// ======================================================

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

  const [editing, setEditing] = useState<Row | null>(null);

  const [form, setForm] = useState<
    Record<string, unknown>
  >({});

  const [saving, setSaving] = useState(false);
  const [busy, setBusy] = useState("");

  const [fieldOptions, setFieldOptions] = useState<
    Record<string, Option[]>
  >({});

  const [optionsLoading, setOptionsLoading] = useState(false);

  // ======================================================
  // CONFIGURATION FIELDS
  // ======================================================

  const allFields = useMemo(
    () => [
      ...config.fields,
      ...(config.filters ?? []),
    ],
    [config.fields, config.filters],
  );

  const dynamicFields = useMemo(
    () =>
      allFields.filter(
        (field) => Boolean(field.optionsEndpoint),
      ),
    [allFields],
  );

  const dynamicFieldKey = useMemo(
    () =>
      dynamicFields
        .map(getFieldKey)
        .sort()
        .join("||"),
    [dynamicFields],
  );

  // ======================================================
  // LOAD DYNAMIC DROPDOWN OPTIONS
  // ======================================================

  useEffect(() => {
    let active = true;

    const loadOptions = async () => {
      setOptionsLoading(true);
      setError("");

      try {
        const results = await Promise.all(
          dynamicFields.map(async (field) => {
            const response = await apiClient.get(
              field.optionsEndpoint!,
            );

            const data = rowsOf(response.data);

            const options = data.rows
              .map((row) => {
                const rawValue = field.optionValue
                  ? row[field.optionValue]
                  : row.id ??
                    Object.entries(row).find(
                      ([key]) => key.endsWith("_id"),
                    )?.[1];

                if (
                  rawValue === undefined ||
                  rawValue === null
                ) {
                  return null;
                }

                const value = String(rawValue);

                return {
                  value,
                  label: getOptionLabel(row, field, value),
                };
              })
              .filter(
                (option): option is Option =>
                  option !== null,
              );

            return [field.key, options] as const;
          }),
        );

        if (active) {
          setFieldOptions(Object.fromEntries(results));
        }
      } catch (err) {
        if (active) {
          setError(
            `Could not load dropdown options: ${
              normalizeApiError(err).message
            }`,
          );
        }
      } finally {
        if (active) {
          setOptionsLoading(false);
        }
      }
    };

    setFieldOptions({});

    if (dynamicFields.length > 0) {
      void loadOptions();
    } else {
      setOptionsLoading(false);
    }

    return () => {
      active = false;
    };
  }, [dynamicFieldKey]);

  // ======================================================
  // LOAD EXAMINATION RECORDS
  // ======================================================

  useEffect(() => {
    let cancelled = false;

    const fetchRecords = async () => {
      setLoading(true);
      setError("");

      const params: Record<string, unknown> = {
        page,
        page_size: PAGE_SIZE,
        ...filters,
      };

      if (search.trim()) {
        params.search = search.trim();
      }

      try {
        const response = await apiClient.get(
          config.endpoint,
          { params },
        );

        if (cancelled) return;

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

    void fetchRecords();

    return () => {
      cancelled = true;
    };
  }, [config.endpoint, page, search, filters]);

  // ======================================================
  // RELOAD RECORDS
  // ======================================================

  const reload = async () => {
    const params: Record<string, unknown> = {
      page,
      page_size: PAGE_SIZE,
      ...filters,
    };

    if (search.trim()) {
      params.search = search.trim();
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
    }
  };

  // ======================================================
  // TABLE COLUMNS
  // ======================================================

  const columns = useMemo(() => {
    const preferred = config.fields.map(
      (field) => field.key,
    );

    const keys = rows.length
      ? Object.keys(rows[0])
      : [];

    return [
      ...preferred.filter((key) => keys.includes(key)),
      ...keys.filter((key) => !preferred.includes(key)),
    ].slice(0, 8);
  }, [rows, config.fields]);

  // ======================================================
  // OPEN CREATE / EDIT FORM
  // ======================================================

  const open = (row?: Row) => {
    const base: Record<string, unknown> = {};

    config.fields.forEach((field) => {
      base[field.key] = row
        ? getFieldValue(row, field)
        : field.type === "checkbox"
          ? false
          : "";
    });

    setForm(base);
    setEditing(row ?? {});
    setError("");
    setNotice("");
  };

  // ======================================================
  // SAVE RECORD
  // ======================================================

  const save = async (event: FormEvent) => {
    event.preventDefault();

    setSaving(true);
    setError("");
    setNotice("");

    try {
      const id =
        editing && Object.keys(editing).length
          ? idOf(editing)
          : "";

      const payload: Record<string, unknown> = {
        ...form,
      };

      config.fields.forEach((field) => {
        if (
          field.optionsEndpoint &&
          !field.required &&
          payload[field.key] === ""
        ) {
          delete payload[field.key];
        }
      });

      if (id) {
        await apiClient.put(
          `${config.endpoint}${encodeURIComponent(id)}/`,
          payload,
        );
      } else {
        await apiClient.post(
          config.endpoint,
          payload,
        );
      }

      setEditing(null);
      setForm({});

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

  // ======================================================
  // DELETE RECORD
  // ======================================================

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
    setNotice("");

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

  // ======================================================
  // PUBLISH / UNPUBLISH RESULTS
  // ======================================================

  const publish = async (
    row: Row,
    shouldPublish: boolean,
  ) => {
    const id = idOf(row);

    if (!id) return;

    setBusy(id);
    setError("");
    setNotice("");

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

  // ======================================================
  // PAGINATION
  // ======================================================

  const pages = Math.max(
    1,
    Math.ceil(count / PAGE_SIZE),
  );

  // ======================================================
  // RENDER
  // ======================================================

  return (
    <section>
      {/* PAGE HEADER */}

      <div className="page-header">
        <div>
          <h1>{config.title}</h1>
          <p>{config.description}</p>
        </div>

        {!config.readOnly && (
          <PermissionGate
            permissions={[PERMISSIONS.EXAMINATIONS]}
          >
            <button
              className="btn btn-primary"
              type="button"
              onClick={() => open()}
            >
              Add {config.title.replace(/s$/i, "")}
            </button>
          </PermissionGate>
        )}
      </div>

      {/* FILTERS */}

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

        {config.filters?.map((field) => (
          field.type === "select" ||
          field.optionsEndpoint ? (
            <select
              key={field.key}
              aria-label={field.label}
              value={filters[field.key] ?? ""}
              onChange={(event) => {
                setFilters((current) => ({
                  ...current,
                  [field.key]: event.target.value,
                }));
                setPage(1);
              }}
            >
              <option value="">
                All {field.label}
              </option>

              {(
                field.optionsEndpoint
                  ? fieldOptions[field.key] ?? []
                  : field.options ?? []
              ).map((option) => (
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
              onChange={(event) => {
                setFilters((current) => ({
                  ...current,
                  [field.key]: event.target.value,
                }));
                setPage(1);
              }}
            />
          )
        ))}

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

      {/* NOTIFICATIONS */}

      {notice && (
        <div className="success-message" role="status">
          {notice}
        </div>
      )}

      {error && <ErrorState message={error} />}

      {/* RECORD TABLE */}

      {loading ? (
        <LoadingState />
      ) : rows.length === 0 ? (
        <EmptyState
          message={`No ${config.title.toLowerCase()} found.`}
        />
      ) : (
        <div className="table-card">
          <div className="table-responsive">
            <table>
              <thead>
                <tr>
                  {columns.map((column) => (
                    <th key={column}>
                      {column.replaceAll("_", " ")}
                    </th>
                  ))}

                  {!config.readOnly && <th>Actions</th>}

                  {config.action && <th>Publication</th>}
                </tr>
              </thead>

              <tbody>
                {rows.map((row, index) => {
                  const id = idOf(row) || String(index);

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
                              type="button"
                              onClick={() => open(row)}
                            >
                              Edit
                            </button>

                            <button
                              className="table-action danger-text"
                              type="button"
                              disabled={busy === id}
                              onClick={() => void remove(row)}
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
                                type="button"
                                disabled={busy === id}
                                onClick={() =>
                                  void publish(row, false)
                                }
                              >
                                Unpublish
                              </button>
                            ) : (
                              <button
                                className="table-action"
                                type="button"
                                disabled={busy === id}
                                onClick={() =>
                                  void publish(row, true)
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
        </div>
      )}

      {/* PAGINATION */}

      <div className="pagination">
        <button
          type="button"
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
          type="button"
          disabled={page >= pages || loading}
          onClick={() =>
            setPage((current) => current + 1)
          }
        >
          Next
        </button>
      </div>

      {/* CREATE / EDIT MODAL */}

      {editing !== null && (
        <div
          className="modal-backdrop"
          role="presentation"
          onMouseDown={(event) => {
            if (event.currentTarget === event.target) {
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
                onClick={() => setEditing(null)}
              >
                Close
              </button>
            </div>

            {optionsLoading && (
              <p>Loading dropdown options...</p>
            )}

            <form onSubmit={save}>
              <div className="form-grid">
                {config.fields.map((field) => {
                  const dynamicOptions =
                    field.optionsEndpoint
                      ? fieldOptions[field.key] ?? []
                      : field.options ?? [];

                  return (
                    <div
                      className="form-group"
                      key={field.key}
                    >
                      <label htmlFor={`exam-${field.key}`}>
                        {field.label}
                        {field.required ? " *" : ""}
                      </label>

                      {field.type === "textarea" ? (
                        <textarea
                          id={`exam-${field.key}`}
                          required={field.required}
                          value={String(form[field.key] ?? "")}
                          onChange={(event) =>
                            setForm((current) => ({
                              ...current,
                              [field.key]: event.target.value,
                            }))
                          }
                        />
                      ) : field.type === "select" ||
                        field.optionsEndpoint ? (
                        <select
                          id={`exam-${field.key}`}
                          required={field.required}
                          value={String(form[field.key] ?? "")}
                          onChange={(event) =>
                            setForm((current) => ({
                              ...current,
                              [field.key]: event.target.value,
                            }))
                          }
                        >
                          <option value="">
                            Select {field.label}
                          </option>

                          {dynamicOptions.map((option) => (
                            <option
                              key={option.value}
                              value={option.value}
                            >
                              {option.label}
                            </option>
                          ))}
                        </select>
                      ) : field.type === "checkbox" ? (
                        <input
                          id={`exam-${field.key}`}
                          type="checkbox"
                          checked={form[field.key] === true}
                          onChange={(event) =>
                            setForm((current) => ({
                              ...current,
                              [field.key]: event.target.checked,
                            }))
                          }
                        />
                      ) : (
                        <input
                          id={`exam-${field.key}`}
                          type={field.type ?? "text"}
                          required={field.required}
                          value={String(form[field.key] ?? "")}
                          onChange={(event) =>
                            setForm((current) => ({
                              ...current,
                              [field.key]:
                                field.type === "number"
                                  ? event.target.value === ""
                                    ? ""
                                    : Number(event.target.value)
                                  : event.target.value,
                            }))
                          }
                        />
                      )}
                    </div>
                  );
                })}
              </div>

              <div className="form-actions">
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={() => setEditing(null)}
                >
                  Cancel
                </button>

                <button
                  className="btn btn-primary"
                  type="submit"
                  disabled={saving || optionsLoading}
                >
                  {saving ? "Saving..." : "Save"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </section>
  );
}
