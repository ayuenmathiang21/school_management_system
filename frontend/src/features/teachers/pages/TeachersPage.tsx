import {
  useCallback,
  useEffect,
  useState,
} from "react";
import { Link } from "react-router-dom";
import { normalizeApiError } from "../../../api/error";
import {
  teacherApi,
  teacherActionsApi,
} from "../../../api/services/teacherApi";
import PermissionGate from "../../../components/auth/PermissionGate";
import { PERMISSIONS } from "../../../constants/permissions";
import LoadingState from "../../../components/common/LoadingState";
import EmptyState from "../../../components/common/EmptyState";
import ErrorState from "../../../components/common/ErrorState";
import type {
  Teacher,
  TeacherStatus,
} from "../../../types/teacher";

const statuses: TeacherStatus[] = [
  "Recruited",
  "Active",
  "On Leave",
  "Suspended",
  "Resigned",
  "Retired",
  "Terminated",
];

export default function TeachersPage() {
  const [rows, setRows] =
    useState<Teacher[]>([]);

  const [count, setCount] =
    useState(0);

  const [page, setPage] =
    useState(1);

  const [search, setSearch] =
    useState("");

  const [query, setQuery] =
    useState("");

  const [status, setStatus] =
    useState("");

  const [loading, setLoading] =
    useState(true);

  const [error, setError] =
    useState("");

  const [busy, setBusy] =
    useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const response =
        await teacherApi.list({
          page,
          search:
            query || undefined,
          status:
            status || undefined,
          page_size: 20,
        });

      setRows(response.results);
      setCount(response.count);
    } catch (err) {
      setError(
        normalizeApiError(err).message,
      );
    } finally {
      setLoading(false);
    }
  }, [page, query, status]);

  useEffect(() => {
    // Backend teacher loading intentionally updates component state.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void load();
  }, [load]);

  const submit = (
    event: React.FormEvent,
  ) => {
    event.preventDefault();

    setPage(1);
    setQuery(search);
  };

  async function action(
    id: string,
    kind:
      | "activate"
      | "suspend"
      | "resign"
      | "retire"
      | "terminate",
  ) {
    if (
      !window.confirm(
        `Confirm ${kind} this teacher?`,
      )
    ) {
      return;
    }

    setBusy(id);

    try {
      const effective_date =
        new Date()
          .toISOString()
          .slice(0, 10);

      if (kind === "activate") {
        await teacherActionsApi.activate(
          id,
          effective_date,
        );
      } else {
        await teacherActionsApi[kind](
          id,
          {
            reason: `${kind} action from administration`,
            effective_date,
          },
        );
      }

      await load();
    } catch (err) {
      setError(
        normalizeApiError(err).message,
      );
    } finally {
      setBusy(null);
    }
  }

  async function remove(id: string) {
    if (
      !window.confirm(
        "Delete this teacher record?",
      )
    ) {
      return;
    }

    setBusy(id);

    try {
      await teacherApi.remove(id);
      await load();
    } catch (err) {
      setError(
        normalizeApiError(err).message,
      );
    } finally {
      setBusy(null);
    }
  }

  const pages = Math.max(
    1,
    Math.ceil(count / 20),
  );

  return (
    <section>
      <div className="page-header">
        <div>
          <h1>Teachers</h1>
          <p>
            Manage teachers, employment
            records and status.
          </p>
        </div>

        <PermissionGate
          permissions={[
            PERMISSIONS.TEACHERS,
          ]}
        >
          <Link
            className="btn btn-primary"
            to="/teachers/new"
          >
            Add teacher
          </Link>
        </PermissionGate>
      </div>

      <form
        className="filter-panel"
        onSubmit={submit}
      >
        <input
          aria-label="Search teachers"
          placeholder="Search name, employee number or email"
          value={search}
          onChange={(e) =>
            setSearch(e.target.value)
          }
        />

        <select
          value={status}
          onChange={(e) => {
            setStatus(e.target.value);
            setPage(1);
          }}
        >
          <option value="">
            All statuses
          </option>

          {statuses.map((teacherStatus) => (
            <option
              key={teacherStatus}
              value={teacherStatus}
            >
              {teacherStatus}
            </option>
          ))}
        </select>

        <button
          type="submit"
          className="btn btn-secondary"
        >
          Search
        </button>

        <button
          type="button"
          className="btn btn-secondary"
          onClick={() => {
            setSearch("");
            setQuery("");
            setStatus("");
            setPage(1);
          }}
        >
          Clear
        </button>
      </form>

      {error && (
        <ErrorState message={error} />
      )}

      {loading ? (
        <LoadingState />
      ) : rows.length === 0 ? (
        <EmptyState message="No teachers found." />
      ) : (
        <div className="table-card">
          <table>
            <thead>
              <tr>
                <th>Employee</th>
                <th>Teacher</th>
                <th>Department</th>
                <th>Designation</th>
                <th>Employment</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>

            <tbody>
              {rows.map((teacher) => (
                <tr
                  key={teacher.teacher_id}
                >
                  <td>
                    {teacher.employee_number}
                  </td>

                  <td>
                    <strong>
                      {teacher.first_name}{" "}
                      {teacher.middle_name || ""}{" "}
                      {teacher.last_name}
                    </strong>
                  </td>

                  <td>
                    {teacher.department}
                  </td>

                  <td>
                    {teacher.designation}
                  </td>

                  <td>
                    {teacher.employment_type}
                  </td>

                  <td>
                    <span className="status-badge">
                      {teacher.status}
                    </span>
                  </td>

                  <td>
                    <div className="table-actions">
                      <Link
                        className="table-action"
                        to={`/teachers/${teacher.teacher_id}`}
                      >
                        View
                      </Link>

                      <PermissionGate
                        permissions={[
                          PERMISSIONS.TEACHERS,
                        ]}
                      >
                        <Link
                          className="table-action"
                          to={`/teachers/${teacher.teacher_id}/edit`}
                        >
                          Edit
                        </Link>

                        {teacher.status !==
                          "Active" && (
                          <button
                            className="table-action"
                            disabled={
                              busy ===
                              teacher.teacher_id
                            }
                            onClick={() =>
                              void action(
                                teacher.teacher_id,
                                "activate",
                              )
                            }
                          >
                            Activate
                          </button>
                        )}

                        {teacher.status !==
                          "Suspended" &&
                          teacher.status !==
                            "Terminated" && (
                            <button
                              className="table-action"
                              disabled={
                                busy ===
                                teacher.teacher_id
                              }
                              onClick={() =>
                                void action(
                                  teacher.teacher_id,
                                  "suspend",
                                )
                              }
                            >
                              Suspend
                            </button>
                          )}

                        <button
                          className="table-action danger-text"
                          disabled={
                            busy ===
                            teacher.teacher_id
                          }
                          onClick={() =>
                            void remove(
                              teacher.teacher_id,
                            )
                          }
                        >
                          Delete
                        </button>
                      </PermissionGate>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <div className="pagination">
        <button
          disabled={page <= 1}
          onClick={() =>
            setPage(
              (current) => current - 1,
            )
          }
        >
          Previous
        </button>

        <span>
          Page {page} of {pages} · {count}{" "}
          teachers
        </span>

        <button
          disabled={page >= pages}
          onClick={() =>
            setPage(
              (current) => current + 1,
            )
          }
        >
          Next
        </button>
      </div>
    </section>
  );
}