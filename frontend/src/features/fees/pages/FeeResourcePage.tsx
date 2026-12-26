import {
  type FormEvent,
  useCallback,
  useEffect,
  useMemo,
  useState,
} from "react";

import { apiClient } from "../../../api/axios";
import { normalizeApiError } from "../../../api/error";
import LoadingState from "../../../components/common/LoadingState";
import ErrorState from "../../../components/common/ErrorState";
import EmptyState from "../../../components/common/EmptyState";

// ============================================================
// Types
// ============================================================

type FieldMeta = {
  type?: string;
  label?: string;
  required?: boolean;
  read_only?: boolean;
  choices?: {
    value: string | number;
    display_name: string;
  }[];
  max_length?: number;
};

type OptionMeta = {
  actions?: {
    POST?: Record<string, FieldMeta>;
    PUT?: Record<string, FieldMeta>;
    PATCH?: Record<string, FieldMeta>;
  };
};

type ResourceResponse = {
  results?: Record<string, unknown>[];
  next?: unknown;
  previous?: unknown;
};

export interface FeeResourcePageProps {
  title: string;
  description: string;
  endpoint: string;
  readOnly?: boolean;
}

// ============================================================
// Constants
// ============================================================

const PAGE_SIZE = 20;

// ============================================================
// Helpers
// ============================================================

const labelize = (key: string) =>
  key
    .replaceAll("_", " ")
    .replace(/\b\w/g, (character) =>
      character.toUpperCase(),
    );

const initialValue = (
  meta: FieldMeta,
): unknown =>
  meta.type === "boolean" ? false : "";

function resourceId(
  row: Record<string, unknown> | null,
): string {
  if (!row) {
    return "";
  }

  const id = row.id ?? row.pk;

  return id == null ? "" : String(id);
}

// ============================================================
// Component
// ============================================================

export default function FeeResourcePage({
  title,
  description,
  endpoint,
  readOnly = false,
}: FeeResourcePageProps) {
  const [rows, setRows] = useState<
    Record<string, unknown>[]
  >([]);

  const [fields, setFields] = useState<
    Record<string, FieldMeta>
  >({});

  const [loading, setLoading] =
    useState(true);

  const [error, setError] =
    useState("");

  const [search, setSearch] =
    useState("");

  const [page, setPage] =
    useState(1);

  const [hasNext, setHasNext] =
    useState(false);

  const [hasPrevious, setHasPrevious] =
    useState(false);

  const [editing, setEditing] =
    useState<Record<string, unknown> | null>(
      null,
    );

  const [form, setForm] =
    useState<Record<string, unknown>>({});

  const [saving, setSaving] =
    useState(false);

  const [notice, setNotice] =
    useState("");

  // ==========================================================
  // Load Resource
  // ==========================================================

  const load = useCallback(async () => {
    try {
      const response =
        await apiClient.get(endpoint, {
          params: {
            ...(search.trim()
              ? {
                  search: search.trim(),
                }
              : {}),
            page,
            page_size: PAGE_SIZE,
          },
        });

      const responseData =
        response.data as
          | ResourceResponse
          | Record<string, unknown>[];

      if (Array.isArray(responseData)) {
        setRows(responseData);
        setHasNext(false);
        setHasPrevious(false);
      } else {
        setRows(
          responseData.results ?? [],
        );

        setHasNext(
          Boolean(responseData.next),
        );

        setHasPrevious(
          Boolean(
            responseData.previous,
          ),
        );
      }
    } catch (e) {
      setError(
        normalizeApiError(e).message,
      );
    } finally {
      setLoading(false);
    }
  }, [endpoint, page, search]);

  // ==========================================================
  // Load Resource When Parameters Change
  // ==========================================================

  useEffect(() => {
    let cancelled = false;

    const fetchResource = async () => {
      setLoading(true);
      setError("");

      try {
        const response =
          await apiClient.get(endpoint, {
            params: {
              ...(search.trim()
                ? {
                    search: search.trim(),
                  }
                : {}),
              page,
              page_size: PAGE_SIZE,
            },
          });

        if (cancelled) {
          return;
        }

        const responseData =
          response.data as
            | ResourceResponse
            | Record<string, unknown>[];

        if (Array.isArray(responseData)) {
          setRows(responseData);
          setHasNext(false);
          setHasPrevious(false);
        } else {
          setRows(
            responseData.results ?? [],
          );

          setHasNext(
            Boolean(responseData.next),
          );

          setHasPrevious(
            Boolean(
              responseData.previous,
            ),
          );
        }
      } catch (e) {
        if (!cancelled) {
          setError(
            normalizeApiError(e).message,
          );
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    };

    void fetchResource();

    return () => {
      cancelled = true;
    };
  }, [endpoint, page, search]);

  // ==========================================================
  // Load Backend Form Metadata
  // ==========================================================

  useEffect(() => {
    if (readOnly) {
      return;
    }

    let cancelled = false;

    const loadOptions = async () => {
      try {
        const response =
          await apiClient.options(
            endpoint,
          );

        if (cancelled) {
          return;
        }

        const meta =
          response.data as OptionMeta;

        setFields(
          meta.actions?.POST ??
            meta.actions?.PUT ??
            meta.actions?.PATCH ??
            {},
        );
      } catch {
        if (!cancelled) {
          setFields({});
        }
      }
    };

    void loadOptions();

    return () => {
      cancelled = true;
    };
  }, [endpoint, readOnly]);

  // ==========================================================
  // Writable Fields
  // ==========================================================

  const writableFields = useMemo(
    () =>
      Object.entries(fields).filter(
        ([, meta]) =>
          !meta.read_only,
      ),
    [fields],
  );

  // ==========================================================
  // Table Columns
  // ==========================================================

  const columns = useMemo(
    () =>
      rows.length
        ? Object.keys(rows[0])
            .filter(
              (key) =>
                !key.endsWith("_url"),
            )
            .slice(0, 8)
        : [],
    [rows],
  );

  // ==========================================================
  // Create
  // ==========================================================

  const startCreate = () => {
    const values: Record<
      string,
      unknown
    > = {};

    writableFields.forEach(
      ([key, meta]) => {
        values[key] =
          initialValue(meta);
      },
    );

    setEditing({});
    setForm(values);
    setError("");
    setNotice("");
  };

  // ==========================================================
  // Edit
  // ==========================================================

  const startEdit = (
    row: Record<string, unknown>,
  ) => {
    const values: Record<
      string,
      unknown
    > = {};

    writableFields.forEach(
      ([key, meta]) => {
        values[key] =
          row[key] ??
          initialValue(meta);
      },
    );

    setEditing(row);
    setForm(values);
    setError("");
    setNotice("");
  };

  // ==========================================================
  // Save
  // ==========================================================

  const save = async (
    event: FormEvent,
  ) => {
    event.preventDefault();

    setSaving(true);
    setError("");
    setNotice("");

    try {
      const id = resourceId(editing);

      if (id) {
        await apiClient.patch(
          `${endpoint}${encodeURIComponent(
            id,
          )}/`,
          form,
        );
      } else {
        await apiClient.post(
          endpoint,
          form,
        );
      }

      setEditing(null);

      setNotice(
        id
          ? "Updated successfully."
          : "Created successfully.",
      );

      await load();
    } catch (e) {
      setError(
        normalizeApiError(e).message,
      );
    } finally {
      setSaving(false);
    }
  };

  // ==========================================================
  // Delete
  // ==========================================================

  const remove = async (
    row: Record<string, unknown>,
  ) => {
    const id = resourceId(row);

    if (
      !id ||
      !window.confirm(
        `Delete this ${title
          .toLowerCase()
          .replace(/s$/, "")}?`,
      )
    ) {
      return;
    }

    setError("");
    setNotice("");

    try {
      await apiClient.delete(
        `${endpoint}${encodeURIComponent(
          id,
        )}/`,
      );

      setNotice(
        "Deleted successfully.",
      );

      await load();
    } catch (e) {
      setError(
        normalizeApiError(e).message,
      );
    }
  };

  // ==========================================================
  // Render
  // ==========================================================

  return (
    <section>
      {/* ======================================================
          Header
      ====================================================== */}

      <div className="page-header">
        <div>
          <h1>{title}</h1>
          <p>{description}</p>
        </div>

        {!readOnly &&
          writableFields.length > 0 && (
            <button
              type="button"
              className="btn btn-primary"
              onClick={startCreate}
            >
              Add{" "}
              {title.replace(
                /s$/,
                "",
              )}
            </button>
          )}
      </div>

      {/* ======================================================
          Notice
      ====================================================== */}

      {notice && (
        <div
          className="success-message"
          role="status"
        >
          {notice}
        </div>
      )}

      {/* ======================================================
          Error
      ====================================================== */}

      {error && (
        <ErrorState message={error} />
      )}

      {/* ======================================================
          Search
      ====================================================== */}

      <div className="table-card fee-toolbar">
        <label
          htmlFor={`${endpoint}-search`}
        >
          Search

          <input
            id={`${endpoint}-search`}
            value={search}
            onChange={(event) => {
              setPage(1);
              setSearch(
                event.target.value,
              );
            }}
            placeholder={`Search ${title.toLowerCase()}...`}
          />
        </label>
      </div>

      {/* ======================================================
          Table
      ====================================================== */}

      {loading ? (
        <LoadingState />
      ) : !rows.length ? (
        <EmptyState
          message={`No ${title.toLowerCase()} found.`}
        />
      ) : (
        <div className="table-card table-responsive">
          <table>
            <thead>
              <tr>
                {columns.map(
                  (column) => (
                    <th key={column}>
                      {labelize(column)}
                    </th>
                  ),
                )}

                {!readOnly && (
                  <th>Actions</th>
                )}
              </tr>
            </thead>

            <tbody>
              {rows.map(
                (row, index) => {
                  const id =
                    resourceId(row) ||
                    String(index);

                  return (
                    <tr key={id}>
                      {columns.map(
                        (column) => (
                          <td
                            key={
                              column
                            }
                          >
                            {typeof row[
                              column
                            ] ===
                              "object" &&
                            row[
                              column
                            ] !== null
                              ? JSON.stringify(
                                  row[
                                    column
                                  ],
                                )
                              : String(
                                  row[
                                    column
                                  ] ??
                                    "—",
                                )}
                          </td>
                        ),
                      )}

                      {!readOnly && (
                        <td>
                          <button
                            type="button"
                            className="btn btn-secondary"
                            onClick={() =>
                              startEdit(
                                row,
                              )
                            }
                          >
                            Edit
                          </button>{" "}

                          <button
                            type="button"
                            className="btn btn-danger"
                            onClick={() =>
                              void remove(
                                row,
                              )
                            }
                          >
                            Delete
                          </button>
                        </td>
                      )}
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

      <div className="form-actions">
        <button
          type="button"
          className="btn btn-secondary"
          disabled={
            !hasPrevious ||
            loading
          }
          onClick={() =>
            setPage(
              (current) =>
                current - 1,
            )
          }
        >
          Previous
        </button>

        <span>
          Page {page}
        </span>

        <button
          type="button"
          className="btn btn-secondary"
          disabled={
            !hasNext ||
            loading
          }
          onClick={() =>
            setPage(
              (current) =>
                current + 1,
            )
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
          <form
            className="modal-card"
            onSubmit={save}
          >
            {/* ==================================================
                Modal Header
            ================================================== */}

            <div className="page-header">
              <h2>
                {resourceId(
                  editing,
                )
                  ? `Edit ${title}`
                  : `Add ${title.replace(
                      /s$/,
                      "",
                    )}`}
              </h2>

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

            {/* ==================================================
                Form
            ================================================== */}

            {!writableFields.length ? (
              <p>
                The backend does not
                expose writable fields
                for this resource.
              </p>
            ) : (
              <div className="form-grid">
                {writableFields.map(
                  ([key, meta]) => (
                    <label key={key}>
                      {meta.label ??
                        labelize(key)}

                      {meta.required
                        ? " *"
                        : ""}

                      {/* ========================================
                          Choice Field
                      ======================================== */}

                      {meta.choices ? (
                        <select
                          required={
                            meta.required
                          }
                          value={String(
                            form[key] ??
                              "",
                          )}
                          onChange={(
                            event,
                          ) =>
                            setForm(
                              (
                                value,
                              ) => ({
                                ...value,
                                [key]:
                                  event
                                    .target
                                    .value,
                              }),
                            )
                          }
                        >
                          <option value="">
                            Select...
                          </option>

                          {meta.choices.map(
                            (
                              choice,
                            ) => (
                              <option
                                key={String(
                                  choice.value,
                                )}
                                value={String(
                                  choice.value,
                                )}
                              >
                                {
                                  choice.display_name
                                }
                              </option>
                            ),
                          )}
                        </select>
                      ) : meta.type ===
                        "boolean" ? (
                        /* ======================================
                            Boolean Field
                        ====================================== */

                        <input
                          type="checkbox"
                          checked={
                            form[key] ===
                            true
                          }
                          onChange={(
                            event,
                          ) =>
                            setForm(
                              (
                                value,
                              ) => ({
                                ...value,
                                [key]:
                                  event
                                    .target
                                    .checked,
                              }),
                            )
                          }
                        />
                      ) : (
                        /* ======================================
                            Standard Field
                        ====================================== */

                        <input
                          type={
                            meta.type ===
                              "integer" ||
                            meta.type ===
                              "decimal" ||
                            meta.type ===
                              "float"
                              ? "number"
                              : meta.type ===
                                  "date"
                                ? "date"
                                : meta.type ===
                                    "datetime"
                                  ? "datetime-local"
                                  : meta.type ===
                                      "time"
                                    ? "time"
                                    : "text"
                          }
                          required={
                            meta.required
                          }
                          maxLength={
                            meta.max_length
                          }
                          value={String(
                            form[key] ??
                              "",
                          )}
                          onChange={(
                            event,
                          ) =>
                            setForm(
                              (
                                value,
                              ) => ({
                                ...value,
                                [key]:
                                  event
                                    .target
                                    .value,
                              }),
                            )
                          }
                        />
                      )}
                    </label>
                  ),
                )}
              </div>
            )}

            {/* ==================================================
                Modal Actions
            ================================================== */}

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
                disabled={
                  saving ||
                  writableFields.length ===
                    0
                }
              >
                {saving
                  ? "Saving..."
                  : "Save"}
              </button>
            </div>
          </form>
        </div>
      )}
    </section>
  );
}