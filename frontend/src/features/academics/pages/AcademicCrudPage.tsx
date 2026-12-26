import {
  useCallback,
  useEffect,
  useMemo,
  useState,
} from "react";
import type { FormEvent } from "react";

import { normalizeApiError } from "../../../api/error";
import { apiClient } from "../../../api/axios";
import PermissionGate from "../../../components/auth/PermissionGate";
import { PERMISSIONS } from "../../../constants/permissions";
import LoadingState from "../../../components/common/LoadingState";
import EmptyState from "../../../components/common/EmptyState";
import ErrorState from "../../../components/common/ErrorState";

// ============================================================
// Types
// ============================================================

type FieldType =
  | "text"
  | "number"
  | "date"
  | "time"
  | "boolean"
  | "textarea"
  | "select";

export interface AcademicField {
  key: string;
  label: string;
  type?: FieldType;
  required?: boolean;
  options?: string[];
  optionsEndpoint?: string;
  optionValue?: string;
  optionLabel?: string;
}

export interface AcademicCrudConfig {
  title: string;
  description: string;
  endpoint: string;
  fields: AcademicField[];
  searchPlaceholder?: string;
  filterKey?: string;
  filterLabel?: string;
  action?: "current-year" | "apply-promotion";
  detailAction?: "section-students" | "subject-teachers";
}

type Row = Record<string, unknown>;

type ListResult = {
  rows: Row[];
  count: number;
};

// ============================================================
// Constants
// ============================================================

const PAGE_SIZE = 20;

// ============================================================
// Helpers
// ============================================================

function rowId(row: Row): string | undefined {
  const key = Object.keys(row).find(
    (value) =>
      value === "id" ||
      value.endsWith("_id"),
  );

  const value = key
    ? row[key]
    : undefined;

  if (
    value === null ||
    value === undefined
  ) {
    return undefined;
  }

  return String(value);
}

function display(value: unknown): string {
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

function normalizeRows(
  data: unknown,
): ListResult {
  const response = data as
    | {
        results?: Row[];
        count?: number;
      }
    | Row[];

  if (Array.isArray(response)) {
    return {
      rows: response,
      count: response.length,
    };
  }

  return {
    rows: response.results ?? [],
    count:
      response.count ??
      response.results?.length ??
      0,
  };
}

// ============================================================
// Component
// ============================================================

export default function AcademicCrudPage({
  config,
}: {
  config: AcademicCrudConfig;
}) {
  const [rows, setRows] =
    useState<Row[]>([]);

  const [count, setCount] =
    useState(0);

  const [page, setPage] =
    useState(1);

  const [search, setSearch] =
    useState("");

  const [filter, setFilter] =
    useState("");

  const [loading, setLoading] =
    useState(true);

  const [error, setError] =
    useState("");

  const [notice, setNotice] =
    useState("");

  const [editing, setEditing] =
    useState<Row | null>(null);

  const [form, setForm] =
    useState<Record<string, unknown>>(
      {},
    );

  const [fieldOptions, setFieldOptions] =
  useState<
    Record<
      string,
      { value: string; label: string }[]
    >
  >({});

  const [saving, setSaving] =
    useState(false);

  const [busy, setBusy] =
    useState<string | null>(null);

  // ==========================================================
  // Load Records
  // ==========================================================

  const load = useCallback(
    async (): Promise<ListResult> => {
      const response =
        await apiClient.get(
          config.endpoint,
          {
            params: {
              page,
              page_size: PAGE_SIZE,
              search:
                search.trim() ||
                undefined,
              ...(config.filterKey &&
              filter.trim()
                ? {
                    [config.filterKey]:
                      filter.trim(),
                  }
                : {}),
            },
          },
        );

      return normalizeRows(
        response.data,
      );
    },
    [
      config.endpoint,
      config.filterKey,
      filter,
      page,
      search,
    ],
  );

  // ==========================================================

// ==========================================================
// Load Dynamic Dropdown Options
// ==========================================================

useEffect(() => {
  let cancelled = false;

  const loadFieldOptions = async () => {
    try {
      const dynamicFields =
        config.fields.filter(
          (field) => field.optionsEndpoint,
        );

      const entries = await Promise.all(
        dynamicFields.map(async (field) => {
          const response = await apiClient.get(
            field.optionsEndpoint!,
            {
              params: {
                page: 1,
                page_size: 100,
              },
            },
          );

          const result = normalizeRows(
            response.data,
          );

          const options = result.rows
            .map((row) => {
              const value = field.optionValue
                ? row[field.optionValue]
                : rowId(row);

              const label = field.optionLabel
                ? row[field.optionLabel]
                : value;

              if (
                value === undefined ||
                value === null
              ) {
                return null;
              }

              return {
                value: String(value),
                label: display(label),
              };
            })
            .filter(
              (
                option,
              ): option is {
                value: string;
                label: string;
              } => option !== null,
            );

          return [field.key, options] as const;
        }),
      );

      if (!cancelled) {
        setFieldOptions(
          Object.fromEntries(entries),
        );
      }
    } catch (err) {
      if (!cancelled) {
        setError(
          normalizeApiError(err).message,
        );
      }
    }
  };

  void loadFieldOptions();

  return () => {
    cancelled = true;
  };
}, [config.fields]);


  // Backend Synchronization
  // ==========================================================

  useEffect(() => {
    let cancelled = false;

    const fetchRecords =
      async () => {
        try {
          const result =
            await load();

          if (cancelled) {
            return;
          }

          setRows(result.rows);
          setCount(result.count);
          setError("");
        } catch (err) {
          if (cancelled) {
            return;
          }

          setError(
            normalizeApiError(err)
              .message,
          );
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
  }, [load]);

  // ==========================================================
  // Columns
  // ==========================================================

  const columns = useMemo(() => {
    const preferred =
      config.fields.map(
        (field) => field.key,
      );

    const keys = rows.length
      ? Object.keys(rows[0])
      : [];

    return [
      ...preferred.filter(
        (key) => keys.includes(key),
      ),
      ...keys.filter(
        (key) =>
          !preferred.includes(key),
      ),
    ].slice(0, 7);
  }, [rows, config.fields]);

  // ==========================================================
  // Create
  // ==========================================================

  const openCreate = () => {
    const initial: Record<
      string,
      unknown
    > = {};

    config.fields.forEach(
      (field) => {
        initial[field.key] =
          field.type === "boolean"
            ? false
            : "";
      },
    );

    setForm(initial);
    setEditing({});
    setError("");
    setNotice("");
  };

  // ==========================================================
  // Edit
  // ==========================================================

  const openEdit = (row: Row) => {
    const next: Record<
      string,
      unknown
    > = {};

    config.fields.forEach(
      (field) => {
        next[field.key] =
          row[field.key] ??
          (field.type === "boolean"
            ? false
            : "");
      },
    );

    setForm(next);
    setEditing(row);
    setError("");
    setNotice("");
  };

  // ==========================================================
  // Save
  // ==========================================================

  
  const save = async (
    event: FormEvent<HTMLFormElement>,
  ) => {
    event.preventDefault();

    setSaving(true);
    setError("");
    setNotice("");

    const payload: Record<string, unknown> = {};

    config.fields.forEach((field) => {
      const value = form[field.key];

      if (field.type === "number") {
        if (
          value === "" ||
          value === null ||
          value === undefined
        ) {
          if (field.required) {
            payload[field.key] = value;
          }
          return;
        }

        payload[field.key] = Number(value);
        return;
      }

      payload[field.key] = value;
    });

    try {
      const id = editing
        ? rowId(editing)
        : undefined;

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

      setNotice(
        id
          ? "Record updated successfully."
          : "Record created successfully.",
      );

      const result = await load();

      setRows(result.rows);
      setCount(result.count);
      setLoading(false);
    } catch (err) {
      setError(
        normalizeApiError(err).message,
      );
    } finally {
      setSaving(false);
    }
  };

  // ==========================================================
  // Delete
  // ==========================================================

  const remove = async (row: Row) => {
    const id = rowId(row);

    if (!id) {
      return;
    }

    const confirmed =
      window.confirm(
        `Delete this ${config.title
          .toLowerCase()
          .replace(
            /s$/i,
            "",
          )} record?`,
      );

    if (!confirmed) {
      return;
    }

    setBusy(id);
    setError("");
    setNotice("");

    try {
      await apiClient.delete(
        `${config.endpoint}${encodeURIComponent(
          id,
        )}/`,
      );

      setNotice(
        "Record deleted successfully.",
      );

      const result = await load();

      setRows(result.rows);
      setCount(result.count);
      setLoading(false);
    } catch (err) {
      setError(
        normalizeApiError(err).message,
      );
    } finally {
      setBusy(null);
    }
  };

  // ==========================================================
  // Detail Action
  // ==========================================================

  const detail = async (
    row: Row,
  ) => {
    const id = rowId(row);

    if (
      !id ||
      !config.detailAction
    ) {
      return;
    }

    setBusy(id);
    setError("");
    setNotice("");

    try {
      const path =
        config.detailAction ===
        "section-students"
          ? `sections/${id}/students/`
          : `subjects/${id}/teachers/`;

      const response =
        await apiClient.get(path);

      const result =
        normalizeRows(
          response.data,
        );

      setRows(result.rows);
      setCount(result.count);

      setNotice(
        config.detailAction ===
        "section-students"
          ? `Showing ${result.count} enrollment records for this section.`
          : `Showing ${result.count} teacher assignments for this subject.`,
      );
    } catch (err) {
      setError(
        normalizeApiError(err).message,
      );
    } finally {
      setBusy(null);
    }
  };

  // ==========================================================
  // Special Action
  // ==========================================================

  const special = async (
    row: Row,
  ) => {
    const id = rowId(row);

    if (!id) {
      return;
    }

    setBusy(id);
    setError("");
    setNotice("");

    try {
      if (
        config.action ===
        "current-year"
      ) {
        await apiClient.post(
          `${config.endpoint}${encodeURIComponent(
            id,
          )}/set_current/`,
        );

        setNotice(
          "Academic year set as current.",
        );
      } else if (
        config.action ===
        "apply-promotion"
      ) {
        const confirmed =
          window.confirm(
            "Apply this promotion? This changes the student's academic placement.",
          );

        if (!confirmed) {
          return;
        }

        await apiClient.post(
          `${config.endpoint}${encodeURIComponent(
            id,
          )}/apply/`,
        );

        setNotice(
          "Promotion applied successfully.",
        );
      }

      const result = await load();

      setRows(result.rows);
      setCount(result.count);
      setLoading(false);
    } catch (err) {
      setError(
        normalizeApiError(err).message,
      );
    } finally {
      setBusy(null);
    }
  };

  // ==========================================================
  // Search
  // ==========================================================

  const handleSearch = (
    event: FormEvent<HTMLFormElement>,
  ) => {
    event.preventDefault();

    setLoading(true);
    setPage(1);
  };

  // ==========================================================
  // Clear Filters
  // ==========================================================

  const handleClear = () => {
    setSearch("");
    setFilter("");
    setPage(1);
    setLoading(true);
    setError("");
    setNotice("");
  };

  // ==========================================================
  // Pagination
  // ==========================================================

  const pages = Math.max(
    1,
    Math.ceil(
      count / PAGE_SIZE,
    ),
  );

  const handlePrevious = () => {
    if (
      page <= 1 ||
      loading
    ) {
      return;
    }

    setLoading(true);
    setPage(
      (current) => current - 1,
    );
  };

  const handleNext = () => {
    if (
      page >= pages ||
      loading
    ) {
      return;
    }

    setLoading(true);
    setPage(
      (current) => current + 1,
    );
  };

  // ==========================================================
  // Render
  // ==========================================================

  return (
    <section className="academic-crud-page">

      {/* ======================================================
          Header
      ====================================================== */}

      <div className="page-header">

        <div>
          <h1>
            {config.title}
          </h1>

          <p>
            {config.description}
          </p>
        </div>

        <PermissionGate
          permissions={[
            PERMISSIONS.ACADEMICS,
          ]}
        >
          <button
            type="button"
            className="btn btn-primary"
            onClick={openCreate}
          >
            Add{" "}
            {config.title.replace(
              /s$/i,
              "",
            )}
          </button>
        </PermissionGate>

      </div>

      {/* ======================================================
          Filters
      ====================================================== */}

      <form
        className="filter-panel"
        onSubmit={handleSearch}
      >

        <input
          aria-label={`Search ${config.title}`}
          placeholder={
            config.searchPlaceholder ??
            `Search ${config.title.toLowerCase()}...`
          }
          value={search}
          onChange={(event) =>
            setSearch(
              event.target.value,
            )
          }
        />

        {config.filterKey && (
          <input
            aria-label={
              config.filterLabel ??
              config.filterKey
            }
            placeholder={
              config.filterLabel ??
              config.filterKey
            }
            value={filter}
            onChange={(event) =>
              setFilter(
                event.target.value,
              )
            }
          />
        )}

        <button
          type="submit"
          className="btn btn-secondary"
        >
          Search
        </button>

        <button
          type="button"
          className="btn btn-secondary"
          onClick={handleClear}
        >
          Clear
        </button>

      </form>

      {/* ======================================================
          Messages
      ====================================================== */}

      {notice && (
        <div
          className="success-message"
          role="status"
        >
          {notice}
        </div>
      )}

      {error && (
        <ErrorState
          message={error}
        />
      )}

      {/* ======================================================
          Table
      ====================================================== */}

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
                {columns.map(
                  (column) => (
                    <th key={column}>
                      {column.replaceAll(
                        "_",
                        " ",
                      )}
                    </th>
                  ),
                )}

                <th>
                  Actions
                </th>
              </tr>
            </thead>

            <tbody>

              {rows.map(
                (row, index) => {
                  const id =
                    rowId(row);

                  return (
                    <tr
                      key={
                        id ??
                        String(index)
                      }
                    >

                      {columns.map(
                        (column) => (
                          <td
                            key={
                              column
                            }
                          >
                            {display(
                              row[
                                column
                              ],
                            )}
                          </td>
                        ),
                      )}

                      <td>

                        <div className="table-actions">

                          <PermissionGate
                            permissions={[
                              PERMISSIONS.ACADEMICS,
                            ]}
                          >

                            <button
                              type="button"
                              className="table-action"
                              onClick={() =>
                                openEdit(
                                  row,
                                )
                              }
                            >
                              Edit
                            </button>

                            <button
                              type="button"
                              className="table-action danger-text"
                              disabled={
                                busy ===
                                id
                              }
                              onClick={() =>
                                void remove(
                                  row,
                                )
                              }
                            >
                              Delete
                            </button>

                            {config.detailAction && (
                              <button
                                type="button"
                                className="table-action"
                                disabled={
                                  busy ===
                                  id
                                }
                                onClick={() =>
                                  void detail(
                                    row,
                                  )
                                }
                              >
                                {config.detailAction ===
                                "section-students"
                                  ? "Students"
                                  : "Teachers"}
                              </button>
                            )}

                            {config.action && (
                              <button
                                type="button"
                                className="table-action"
                                disabled={
                                  busy ===
                                  id
                                }
                                onClick={() =>
                                  void special(
                                    row,
                                  )
                                }
                              >
                                {config.action ===
                                "current-year"
                                  ? "Set current"
                                  : "Apply"}
                              </button>
                            )}

                          </PermissionGate>

                        </div>

                      </td>

                    </tr>
                  );
                },
              )}

            </tbody>

          </table>

        </div>
      )}

      {/* ======================================================
          Pagination
      ====================================================== */}

      <div className="pagination">

        <button
          type="button"
          disabled={
            page <= 1 ||
            loading
          }
          onClick={
            handlePrevious
          }
        >
          Previous
        </button>

        <span>
          Page {page} of{" "}
          {pages} · {count}{" "}
          records
        </span>

        <button
          type="button"
          disabled={
            page >= pages ||
            loading
          }
          onClick={
            handleNext
          }
        >
          Next
        </button>

      </div>

      {/* ======================================================
          Create / Edit Modal
      ====================================================== */}

      {editing !== null && (
        <div
          className="modal-backdrop"
          role="presentation"
          onMouseDown={(event) => {
            if (
              event.currentTarget ===
              event.target
            ) {
              setEditing(null);
            }
          }}
        >

          <div
            className="modal-card"
            role="dialog"
            aria-modal="true"
            aria-labelledby="academic-form-title"
          >

            <div className="page-header">

              <div>

                <h2 id="academic-form-title">
                  {Object.keys(
                    editing,
                  ).length
                    ? `Edit ${config.title}`
                    : `Add ${config.title}`}
                </h2>

                <p>
                  Enter the fields
                  supported by the
                  academic API.
                </p>

              </div>

              <button
                type="button"
                className="btn btn-secondary"
                onClick={() =>
                  setEditing(null)
                }
              >
                Close
              </button>

            </div>

            <form
              onSubmit={save}
            >

              <div className="form-grid">

                {config.fields.map(
                  (field) => (
                    <div
                      className="form-group"
                      key={
                        field.key
                      }
                    >

                      <label
                        htmlFor={`academic-${field.key}`}
                      >
                        {field.label}

                        {field.required
                          ? " *"
                          : ""}
                      </label>

                      {/* Textarea */}

                      {field.type ===
                      "textarea" ? (
                        <textarea
                          id={`academic-${field.key}`}
                          required={
                            field.required
                          }
                          value={String(
                            form[
                              field.key
                            ] ?? "",
                          )}
                          
                          onChange={(event) =>
                            setForm((current) => ({
                              ...current,
                              [field.key]: event.target.value,
                            }))
                          }

                        />
                      ) : field.type === "select" ? (
                        /* Static or Dynamic Select */
                        <select
                          id={`academic-${field.key}`}
                          required={field.required}
                          value={String(
                            form[field.key] ?? "",
                          )}
                          onChange={(event) =>
                            setForm((current) => ({
                              ...current,
                              [field.key]: event.target.value,
                            }))
                          }
                        >
                          <option value="">
                            Select...
                          </option>

                          {field.optionsEndpoint
                            ? fieldOptions[field.key]?.map(
                                (option) => (
                                  <option
                                    key={option.value}
                                    value={option.value}
                                  >
                                    {option.label}
                                  </option>
                                ),
                              )
                            : field.options?.map(
                                (option) => (
                                  <option
                                    key={option}
                                    value={option}
                                  >
                                    {option}
                                  </option>
                                ),
                              )}
                        </select>
                      ) : field.type ===
                        "boolean" ? (
                        /* Boolean */
                        <input
                          id={`academic-${field.key}`}
                          type="checkbox"
                          checked={Boolean(
                            form[
                              field.key
                            ],
                          )}
                          onChange={(
                            event,
                          ) =>
                            setForm(
                              (
                                current,
                              ) => ({
                                ...current,
                                [field.key]:
                                  event
                                    .target
                                    .checked,
                              }),
                            )
                          }
                        />
                      ) : (
                        /* Standard Input */
                        <input
                          id={`academic-${field.key}`}
                          type={
                            field.type ??
                            "text"
                          }
                          required={
                            field.required
                          }
                          value={String(
                            form[
                              field.key
                            ] ?? "",
                          )}
                         
                          onChange={(event) =>
                            setForm((current) => ({
                              ...current,
                              [field.key]: event.target.value,
                            }))
                          }

                        />
                      )}

                    </div>
                  ),
                )}

              </div>

              <div className="form-actions">

                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={() =>
                    setEditing(null)
                  }
                  disabled={saving}
                >
                  Cancel
                </button>

                <button
                  type="submit"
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