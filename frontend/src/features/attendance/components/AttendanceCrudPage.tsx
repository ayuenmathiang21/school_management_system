
import { useEffect, useMemo, useState } from "react";
import type { FormEvent } from "react";
import { apiClient } from "../../../api/axios";
import { normalizeApiError } from "../../../api/error";
import PermissionGate from "../../../components/auth/PermissionGate";
import { PERMISSIONS } from "../../../constants/permissions";
import LoadingState from "../../../components/common/LoadingState";
import EmptyState from "../../../components/common/EmptyState";
import ErrorState from "../../../components/common/ErrorState";

type Row = Record<string, unknown>;

type Mode = "sessions" | "records" | "teacher" | "summary";

type SelectOption = {
  value: string;
  label: string;
};

type RelationshipConfig = {
  endpoint: string;
  idFields: string[];
  labelFields: string[];
};

const PAGE_SIZE = 20;

const endpoints: Record<Mode, string> = {
  sessions: "attendance-sessions/",
  records: "attendance-records/",
  teacher: "teacher-attendance/",
  summary: "attendance-summary/",
};

const statusOptions = {
  records: ["Present", "Absent", "Late", "Excused"],
  teacher: ["Present", "Absent", "Late", "Leave"],
};

const relationshipFields: Record<
  Mode,
  Record<string, RelationshipConfig>
> = {
  sessions: {
    timetable: {
      endpoint: "timetables/",
      idFields: ["timetable_id", "id"],
      labelFields: ["timetable_name", "subject_name", "class_name"],
    },
    teacher: {
      endpoint: "teachers/",
      idFields: ["teacher_id", "id"],
      labelFields: ["teacher_name", "full_name", "first_name"],
    },
    school_class: {
      endpoint: "classes/",
      idFields: ["class_id", "id"],
      labelFields: ["class_name"],
    },
    section: {
      endpoint: "sections/",
      idFields: ["section_id", "id"],
      labelFields: ["section_name"],
    },
    subject: {
      endpoint: "subjects/",
      idFields: ["subject_id", "id"],
      labelFields: ["subject_name"],
    },
    academic_year: {
      endpoint: "academic-years/",
      idFields: ["academic_year_id", "id"],
      labelFields: ["year_name"],
    },
    term: {
      endpoint: "terms/",
      idFields: ["term_id", "id"],
      labelFields: ["name"],
    },
  },

  records: {
    session: {
      endpoint: "attendance-sessions/",
      idFields: ["session_id", "attendance_session_id", "id"],
      labelFields: ["attendance_date", "date"],
    },
    enrollment: {
      endpoint: "student-enrollments/",
      idFields: ["enrollment_id", "student_enrollment_id", "id"],
      labelFields: ["student_name", "enrollment_number"],
    },
  },

  teacher: {
    teacher: {
      endpoint: "teachers/",
      idFields: ["teacher_id", "id"],
      labelFields: ["teacher_name", "full_name", "first_name"],
    },
  },

  summary: {
    enrollment: {
      endpoint: "student-enrollments/",
      idFields: ["enrollment_id", "student_enrollment_id", "id"],
      labelFields: ["student_name", "enrollment_number"],
    },
    academic_year: {
      endpoint: "academic-years/",
      idFields: ["academic_year_id", "id"],
      labelFields: ["year_name"],
    },
    term: {
      endpoint: "terms/",
      idFields: ["term_id", "id"],
      labelFields: ["name"],
    },
  },
};

function getValue(
  row: Row,
  fields: string[],
): unknown {
  for (const field of fields) {
    const value = row[field];

    if (value !== undefined && value !== null && value !== "") {
      return value;
    }
  }

  return undefined;
}

function idOf(row: Row): string | undefined {
  const value = getValue(row, [
    "id",
    "session_id",
    "attendance_session_id",
    "record_id",
    "attendance_record_id",
    "teacher_attendance_id",
    "summary_id",
    "enrollment_id",
    "student_enrollment_id",
    "timetable_id",
    "teacher_id",
    "class_id",
    "section_id",
    "subject_id",
    "academic_year_id",
    "term_id",
  ]);

  return value === undefined ? undefined : String(value);
}

function valueOf(value: unknown): string {
  if (value === null || value === undefined || value === "") {
    return "—";
  }

  if (typeof value === "object") {
    try {
      return JSON.stringify(value);
    } catch {
      return "—";
    }
  }

  return String(value);
}

function normalize(data: unknown): {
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
    count?: unknown;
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

function getTitle(mode: Mode): string {
  switch (mode) {
    case "sessions":
      return "Attendance Sessions";
    case "records":
      return "Student Attendance";
    case "teacher":
      return "Teacher Attendance";
    case "summary":
      return "Attendance Summary";
  }
}

function getDescription(mode: Mode): string {
  switch (mode) {
    case "sessions":
      return "Create attendance-taking sessions and review their records.";
    case "records":
      return "Record and review student attendance by session and student.";
    case "teacher":
      return "Record daily teacher attendance.";
    case "summary":
      return "Review attendance totals and percentages generated by the backend.";
  }
}

function getPreferredColumns(mode: Mode): string[] {
  switch (mode) {
    case "sessions":
      return [
        "attendance_date",
        "teacher_name",
        "class_name",
        "section_name",
        "subject_name",
        "remarks",
      ];

    case "records":
      return [
        "student_name",
        "class_name",
        "section_name",
        "status",
        "arrival_time",
        "departure_time",
        "remarks",
      ];

    case "teacher":
      return [
        "teacher_name",
        "attendance_date",
        "status",
        "check_in",
        "check_out",
        "remarks",
      ];

    case "summary":
      return [
        "student_name",
        "class_name",
        "section_name",
        "total_days",
        "present_days",
        "absent_days",
        "late_days",
        "excused_days",
        "attendance_percentage",
      ];
  }
}

function getFormFields(mode: Mode): string[] {
  switch (mode) {
    case "sessions":
      return [
        "timetable",
        "attendance_date",
        "teacher",
        "school_class",
        "section",
        "subject",
        "academic_year",
        "term",
        "remarks",
      ];

    case "records":
      return [
        "session",
        "enrollment",
        "status",
        "arrival_time",
        "departure_time",
        "remarks",
      ];

    case "teacher":
      return [
        "teacher",
        "attendance_date",
        "status",
        "check_in",
        "check_out",
        "remarks",
      ];

    case "summary":
      return [
        "enrollment",
        "academic_year",
        "term",
        "total_days",
        "present_days",
        "absent_days",
        "late_days",
        "excused_days",
      ];
  }
}

function createInitialForm(
  mode: Mode,
): Record<string, unknown> {
  const today = new Date().toISOString().slice(0, 10);

  switch (mode) {
    case "sessions":
      return {
        timetable: "",
        attendance_date: today,
        teacher: "",
        school_class: "",
        section: "",
        subject: "",
        academic_year: "",
        term: "",
        remarks: "",
      };

    case "records":
      return {
        session: "",
        enrollment: "",
        status: "Present",
        arrival_time: "",
        departure_time: "",
        remarks: "",
      };

    case "teacher":
      return {
        teacher: "",
        attendance_date: today,
        status: "Present",
        check_in: "",
        check_out: "",
        remarks: "",
      };

    case "summary":
      return {
        enrollment: "",
        academic_year: "",
        term: "",
        total_days: 0,
        present_days: 0,
        absent_days: 0,
        late_days: 0,
        excused_days: 0,
      };
  }
}

function isNumberField(field: string): boolean {
  return [
    "total_days",
    "present_days",
    "absent_days",
    "late_days",
    "excused_days",
  ].includes(field);
}

function isOptionalField(field: string): boolean {
  return [
    "remarks",
    "arrival_time",
    "departure_time",
    "check_in",
    "check_out",
  ].includes(field);
}

function getInputType(field: string): string {
  if (field.includes("date")) return "date";

  if (
    field.includes("time") ||
    field === "check_in" ||
    field === "check_out"
  ) {
    return "time";
  }

  if (isNumberField(field)) return "number";

  return "text";
}

function makeOptionLabel(
  row: Row,
  field: string,
  config: RelationshipConfig,
): string {
  const directLabel = getValue(row, config.labelFields);

  if (field === "teacher") {
    const fullName = [
      row.first_name,
      row.last_name,
    ]
      .filter(Boolean)
      .join(" ");

    return String(
      row.teacher_name ??
      row.full_name ??
      fullName ??
      directLabel ??
      "Teacher",
    );
  }

  if (field === "enrollment") {
    const student = row.student;

    if (student && typeof student === "object") {
      const studentRow = student as Row;

      const fullName = [
        studentRow.first_name,
        studentRow.last_name,
      ]
        .filter(Boolean)
        .join(" ");

      return String(
        studentRow.full_name ??
        fullName ??
        directLabel ??
        "Student enrollment",
      );
    }
  }

  return String(directLabel ?? idOf(row) ?? "Record");
}

export default function AttendanceCrudPage({
  mode,
}: {
  mode: Mode;
}) {
  const [rows, setRows] = useState<Row[]>([]);
  const [count, setCount] = useState(0);

  const [page, setPage] = useState(1);
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("");
  const [date, setDate] = useState("");
  const [student, setStudent] = useState("");
  const [session, setSession] = useState("");
  const [teacher, setTeacher] = useState("");

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const [editing, setEditing] = useState<Row | null>(null);
  const [form, setForm] = useState<Record<string, unknown>>({});
  const [saving, setSaving] = useState(false);
  const [busy, setBusy] = useState<string | null>(null);

  const [fieldOptions, setFieldOptions] = useState<
    Record<string, SelectOption[]>
  >({});

  const title = getTitle(mode);
  const description = getDescription(mode);

  const formFields = useMemo(
    () => getFormFields(mode),
    [mode],
  );

  const availableStatuses =
    mode === "records"
      ? statusOptions.records
      : mode === "teacher"
        ? statusOptions.teacher
        : [];

  // Load dropdown options for the current attendance mode.
  useEffect(() => {
    let active = true;

    const loadOptions = async () => {
      setFieldOptions({});

      const config = relationshipFields[mode];

      try {
        const results = await Promise.all(
          Object.entries(config).map(
            async ([field, settings]) => {
              const response = await apiClient.get(
                settings.endpoint,
              );

              const data = normalize(response.data);

              const options = data.rows
                .map((row) => {
                  const id = getValue(
                    row,
                    settings.idFields,
                  );

                  if (id === undefined) {
                    return null;
                  }

                  return {
                    value: String(id),
                    label: makeOptionLabel(
                      row,
                      field,
                      settings,
                    ),
                  };
                })
                .filter(
                  (option): option is SelectOption =>
                    option !== null,
                );

              return [field, options] as const;
            },
          ),
        );

        if (active) {
          setFieldOptions(Object.fromEntries(results));
        }
      } catch (e) {
        if (active) {
          setError(
            `Could not load dropdown options: ${
              normalizeApiError(e).message
            }`,
          );
        }
      }
    };

    void loadOptions();

    return () => {
      active = false;
    };
  }, [mode]);

  // Load attendance records.
  useEffect(() => {
    let active = true;

    const loadData = async () => {
      setLoading(true);
      setError("");

      const params: Record<string, unknown> = {
        page,
        page_size: PAGE_SIZE,
      };

      if (search) params.search = search;
      if (status) params.status = status;
      if (date) params.date = date;
      if (student) params.student = student;
      if (session) params.session = session;
      if (teacher) params.teacher = teacher;

      try {
        const response = await apiClient.get(
          endpoints[mode],
          { params },
        );

        if (!active) return;

        const data = normalize(response.data);

        setRows(data.rows);
        setCount(data.count);
      } catch (e) {
        if (!active) return;

        setError(normalizeApiError(e).message);
        setRows([]);
        setCount(0);
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    };

    void loadData();

    return () => {
      active = false;
    };
  }, [
    mode,
    page,
    search,
    status,
    date,
    student,
    session,
    teacher,
  ]);

  const columns = useMemo(() => {
    if (!rows.length) return [];

    const preferred = getPreferredColumns(mode);
    const keys = Object.keys(rows[0]);

    return [
      ...preferred.filter((key) => keys.includes(key)),
      ...keys.filter((key) => !preferred.includes(key)),
    ].slice(0, 9);
  }, [rows, mode]);

  const pages = Math.max(1, Math.ceil(count / PAGE_SIZE));

  const openCreate = () => {
    setForm(createInitialForm(mode));
    setEditing({});
    setError("");
    setNotice("");
  };

  const openEdit = (row: Row) => {
    const next: Record<string, unknown> = {};

    formFields.forEach((key) => {
      const value = row[key];

      if (value && typeof value === "object") {
        const relation = value as Row;
        next[key] = idOf(relation) ?? "";
      } else {
        next[key] = value ?? "";
      }
    });

    setForm(next);
    setEditing(row);
    setError("");
    setNotice("");
  };

  const reloadRows = async () => {
    const params: Record<string, unknown> = {
      page,
      page_size: PAGE_SIZE,
    };

    if (search) params.search = search;
    if (status) params.status = status;
    if (date) params.date = date;
    if (student) params.student = student;
    if (session) params.session = session;
    if (teacher) params.teacher = teacher;

    const response = await apiClient.get(
      endpoints[mode],
      { params },
    );

    const data = normalize(response.data);

    setRows(data.rows);
    setCount(data.count);
  };

  const save = async (event: FormEvent) => {
    event.preventDefault();

    setSaving(true);
    setError("");
    setNotice("");

    try {
      const id =
        editing && Object.keys(editing).length
          ? idOf(editing)
          : undefined;

      if (id) {
        await apiClient.put(
          `${endpoints[mode]}${encodeURIComponent(id)}/`,
          form,
        );
      } else {
        await apiClient.post(endpoints[mode], form);
      }

      setEditing(null);

      setNotice(
        id
          ? "Attendance record updated successfully."
          : "Attendance record created successfully.",
      );

      await reloadRows();
    } catch (e) {
      setError(normalizeApiError(e).message);
    } finally {
      setSaving(false);
    }
  };

  const remove = async (row: Row) => {
    const id = idOf(row);

    if (
      !id ||
      !window.confirm("Delete this attendance record?")
    ) {
      return;
    }

    setBusy(id);
    setError("");
    setNotice("");

    try {
      await apiClient.delete(
        `${endpoints[mode]}${encodeURIComponent(id)}/`,
      );

      setNotice("Attendance record deleted successfully.");

      await reloadRows();
    } catch (e) {
      setError(normalizeApiError(e).message);
    } finally {
      setBusy(null);
    }
  };

  const viewSessionRecords = async (row: Row) => {
    const id = idOf(row);

    if (!id) return;

    setBusy(id);
    setError("");
    setNotice("");

    try {
      const response = await apiClient.get(
        `attendance-sessions/${encodeURIComponent(id)}/records/`,
      );

      const data = normalize(response.data);

      setRows(data.rows);
      setCount(data.count);

      setNotice(
        `Showing ${data.count} student attendance records for this session.`,
      );
    } catch (e) {
      setError(normalizeApiError(e).message);
    } finally {
      setBusy(null);
    }
  };

  const clearFilters = () => {
    setSearch("");
    setStatus("");
    setDate("");
    setStudent("");
    setSession("");
    setTeacher("");
    setPage(1);
    setNotice("");
  };

  const submitFilters = (event: FormEvent) => {
    event.preventDefault();
    setPage(1);
  };

  return (
    <section>
      <div className="page-header">
        <div>
          <h1>{title}</h1>
          <p>{description}</p>
        </div>

        {mode !== "summary" && (
          <PermissionGate
            permissions={[PERMISSIONS.ATTENDANCE]}
          >
            <button
              className="btn btn-primary"
              type="button"
              onClick={openCreate}
            >
              Add{" "}
              {mode === "sessions"
                ? "Session"
                : mode === "records"
                  ? "Attendance Record"
                  : "Teacher Attendance"}
            </button>
          </PermissionGate>
        )}
      </div>

      <form
        className="filter-panel"
        onSubmit={submitFilters}
      >
        {mode === "sessions" && (
          <input
            aria-label="Search sessions"
            placeholder="Search sessions..."
            value={search}
            onChange={(event) => setSearch(event.target.value)}
          />
        )}

        {(mode === "records" || mode === "teacher") && (
          <input
            type="date"
            aria-label="Attendance date"
            value={date}
            onChange={(event) => setDate(event.target.value)}
          />
        )}

        {mode === "records" && (
          <>
            <input
              aria-label="Student ID"
              placeholder="Student ID"
              value={student}
              onChange={(event) => setStudent(event.target.value)}
            />

            <input
              aria-label="Session ID"
              placeholder="Session ID"
              value={session}
              onChange={(event) => setSession(event.target.value)}
            />
          </>
        )}

        {mode === "teacher" && (
          <input
            aria-label="Teacher ID"
            placeholder="Teacher ID"
            value={teacher}
            onChange={(event) => setTeacher(event.target.value)}
          />
        )}

        {(mode === "records" || mode === "teacher") && (
          <select
            aria-label="Status"
            value={status}
            onChange={(event) => setStatus(event.target.value)}
          >
            <option value="">All statuses</option>
            {availableStatuses.map((option) => (
              <option key={option} value={option}>
                {option}
              </option>
            ))}
          </select>
        )}

        {mode === "summary" && (
          <input
            aria-label="Student ID"
            placeholder="Student ID"
            value={student}
            onChange={(event) => setStudent(event.target.value)}
          />
        )}

        <button className="btn btn-secondary" type="submit">
          Search
        </button>

        <button
          type="button"
          className="btn btn-secondary"
          onClick={clearFilters}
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
          message={`No ${title.toLowerCase()} found.`}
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
                  <th>Actions</th>
                </tr>
              </thead>

              <tbody>
                {rows.map((row, index) => {
                  const id = idOf(row) ?? String(index);

                  return (
                    <tr key={id}>
                      {columns.map((column) => (
                        <td key={column}>
                          {valueOf(row[column])}
                        </td>
                      ))}

                      <td>
                        <div className="table-actions">
                          <PermissionGate
                            permissions={[PERMISSIONS.ATTENDANCE]}
                          >
                            {mode !== "summary" && (
                              <>
                                <button
                                  className="table-action"
                                  type="button"
                                  onClick={() => openEdit(row)}
                                >
                                  Edit
                                </button>

                                <button
                                  className="table-action danger-text"
                                  type="button"
                                  disabled={busy === id}
                                  onClick={() => void remove(row)}
                                >
                                  {busy === id
                                    ? "Deleting..."
                                    : "Delete"}
                                </button>
                              </>
                            )}

                            {mode === "sessions" && (
                              <button
                                className="table-action"
                                type="button"
                                disabled={busy === id}
                                onClick={() =>
                                  void viewSessionRecords(row)
                                }
                              >
                                Records
                              </button>
                            )}
                          </PermissionGate>
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      )}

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
            aria-labelledby="attendance-form-title"
          >
            <div className="page-header">
              <div>
                <h2 id="attendance-form-title">
                  {Object.keys(editing).length ? "Edit" : "Add"}{" "}
                  {mode === "sessions"
                    ? "Attendance Session"
                    : mode === "records"
                      ? "Student Attendance"
                      : mode === "teacher"
                        ? "Teacher Attendance"
                        : "Attendance Summary"}
                </h2>

                <p>
                  Select existing records from the dropdowns.
                </p>
              </div>

              <button
                className="btn btn-secondary"
                type="button"
                onClick={() => setEditing(null)}
              >
                Close
              </button>
            </div>

            <form onSubmit={save}>
              <div className="form-grid">
                {formFields.map((field) => {
                  const isStatus = field === "status";
                  const relationship =
                    relationshipFields[mode][field];

                  const inputType = getInputType(field);
                  const optional = isOptionalField(field);

                  return (
                    <div className="form-group" key={field}>
                      <label htmlFor={`attendance-${field}`}>
                        {field.replaceAll("_", " ")}
                      </label>

                      {isStatus ? (
                        <select
                          id={`attendance-${field}`}
                          value={String(form[field] ?? "")}
                          onChange={(event) =>
                            setForm((current) => ({
                              ...current,
                              [field]: event.target.value,
                            }))
                          }
                          required
                        >
                          <option value="">Select...</option>
                          {availableStatuses.map((option) => (
                            <option key={option} value={option}>
                              {option}
                            </option>
                          ))}
                        </select>
                      ) : relationship ? (
                        <select
                          id={`attendance-${field}`}
                          value={String(form[field] ?? "")}
                          onChange={(event) =>
                            setForm((current) => ({
                              ...current,
                              [field]: event.target.value,
                            }))
                          }
                          required={!optional}
                        >
                          <option value="">Select...</option>

                          {(fieldOptions[field] ?? []).map(
                            (option) => (
                              <option
                                key={option.value}
                                value={option.value}
                              >
                                {option.label}
                              </option>
                            ),
                          )}
                        </select>
                      ) : (
                        <input
                          id={`attendance-${field}`}
                          type={inputType}
                          value={String(form[field] ?? "")}
                          onChange={(event) =>
                            setForm((current) => ({
                              ...current,
                              [field]:
                                inputType === "number"
                                  ? event.target.value === ""
                                    ? ""
                                    : Number(event.target.value)
                                  : event.target.value,
                            }))
                          }
                          required={!optional}
                        />
                      )}
                    </div>
                  );
                })}
              </div>

              <div className="form-actions">
                <button
                  className="btn btn-secondary"
                  type="button"
                  onClick={() => setEditing(null)}
                >
                  Cancel
                </button>

                <button
                  className="btn btn-primary"
                  type="submit"
                  disabled={saving}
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
