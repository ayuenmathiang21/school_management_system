import {
  useCallback,
  useEffect,
  useState,
} from "react";

import { Link } from "react-router-dom";

import { studentApi } from "../../api/studentApi";
import { normalizeApiError } from "../../api/error";
import PermissionGate from "../../components/auth/PermissionGate";
import { PERMISSIONS } from "../../constants/permissions";

import type {
  Student,
  StudentStatus,
} from "../../types/student";

// ============================================================
// Constants
// ============================================================

const PAGE_SIZE = 20;

const statuses: StudentStatus[] = [
  "Registered",
  "Active",
  "Suspended",
  "Transferred",
  "Withdrawn",
  "Graduated",
  "Alumni",
];

// ============================================================
// Component
// ============================================================

export default function StudentsPage() {
  const [students, setStudents] =
    useState<Student[]>([]);

  const [search, setSearch] =
    useState("");

  const [status, setStatus] =
    useState<StudentStatus | "">("");

  const [page, setPage] =
    useState(1);

  const [total, setTotal] =
    useState(0);

  const [loading, setLoading] =
    useState(true);

  const [error, setError] =
    useState("");

  // ==========================================================
  // Load Students
  // ==========================================================

  const load = useCallback(async () => {
    try {
      const response =
        await studentApi.list({
          page,
          page_size: PAGE_SIZE,
          search:
            search.trim() || undefined,
          status:
            status || undefined,
        });

      setStudents(response.results);
      setTotal(response.count);
      setError("");
    } catch (err) {
      setError(
        normalizeApiError(err).message,
      );
    } finally {
      setLoading(false);
    }
  }, [page, search, status]);

  // ==========================================================
  // Backend Synchronization
  //
  // The effect triggers an asynchronous API request.
  // The API request itself updates React state when it resolves.
  // ==========================================================

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void load();
  }, [load]);

  // ==========================================================
  // Search
  // ==========================================================

  function handleSearchChange(
    value: string,
  ) {
    setLoading(true);
    setPage(1);
    setSearch(value);
  }

  // ==========================================================
  // Status Filter
  // ==========================================================

  function handleStatusChange(
    value: StudentStatus | "",
  ) {
    setLoading(true);
    setPage(1);
    setStatus(value);
  }

  // ==========================================================
  // Clear Filters
  // ==========================================================

  function handleClearFilters() {
    setLoading(true);
    setSearch("");
    setStatus("");
    setPage(1);
  }

  // ==========================================================
  // Pagination
  // ==========================================================

  function handlePreviousPage() {
    if (page <= 1 || loading) {
      return;
    }

    setLoading(true);
    setPage(
      (value) => value - 1,
    );
  }

  function handleNextPage(
    totalPages: number,
  ) {
    if (
      page >= totalPages ||
      loading
    ) {
      return;
    }

    setLoading(true);
    setPage(
      (value) => value + 1,
    );
  }

  const totalPages = Math.max(
    1,
    Math.ceil(
      total / PAGE_SIZE,
    ),
  );

  // ==========================================================
  // Render
  // ==========================================================

  return (
    <section className="students-page">

      {/* ======================================================
          Header
      ====================================================== */}

      <div className="page-header">

        <div>
          <h1>
            Students
          </h1>

          <p>
            Search, review, create,
            and manage student
            records.
          </p>
        </div>

        <PermissionGate
          permissions={[
            PERMISSIONS.STUDENTS,
          ]}
        >
          <Link
            className="button"
            to="/students/create"
          >
            Add Student
          </Link>
        </PermissionGate>

      </div>

      {/* ======================================================
          Statistics
      ====================================================== */}

      <div className="student-statistics">

        <div className="stat-card">
          <span>
            Matching students
          </span>

          <strong>
            {total}
          </strong>
        </div>

        <div className="stat-card">
          <span>
            Page
          </span>

          <strong>
            {page} / {totalPages}
          </strong>
        </div>

        <div className="stat-card">
          <span>
            Page size
          </span>

          <strong>
            {PAGE_SIZE}
          </strong>
        </div>

        <div className="stat-card">
          <span>
            Filter
          </span>

          <strong>
            {status || "All"}
          </strong>
        </div>

      </div>

      {/* ======================================================
          Filters
      ====================================================== */}

      <div className="filter-card student-filters">

        <div className="search-box">

          <label htmlFor="student-search">
            Search
          </label>

          <input
            id="student-search"
            type="search"
            value={search}
            onChange={(event) =>
              handleSearchChange(
                event.target.value,
              )
            }
            placeholder="Name or admission number"
            disabled={loading}
          />

        </div>

        <div className="filter-group">

          <label htmlFor="student-status">
            Status
          </label>

          <select
            id="student-status"
            value={status}
            onChange={(event) =>
              handleStatusChange(
                event.target.value as
                  | StudentStatus
                  | "",
              )
            }
            disabled={loading}
          >
            <option value="">
              All statuses
            </option>

            {statuses.map(
              (value) => (
                <option
                  key={value}
                  value={value}
                >
                  {value}
                </option>
              ),
            )}
          </select>

        </div>

        <button
          className="btn btn-secondary filter-clear"
          type="button"
          onClick={
            handleClearFilters
          }
          disabled={loading}
        >
          Clear
        </button>

      </div>

      {/* ======================================================
          Error
      ====================================================== */}

      {error && (
        <div
          className="alert alert-error"
          role="alert"
        >
          {error}
        </div>
      )}

      {/* ======================================================
          Table
      ====================================================== */}

      <div className="table-container">

        {loading ? (
          <div className="loading-container">
            Loading students…
          </div>
        ) : students.length === 0 ? (
          <div className="empty-state">

            <h3>
              No students found
            </h3>

            <p>
              Try changing the
              search or status
              filter.
            </p>

          </div>
        ) : (
          <table className="student-table">

            <thead>
              <tr>

                <th>
                  Student
                </th>

                <th>
                  Admission No.
                </th>

                <th>
                  Gender
                </th>

                <th>
                  Admission Date
                </th>

                <th>
                  Status
                </th>

                <th>
                  Actions
                </th>

              </tr>
            </thead>

            <tbody>

              {students.map(
                (student) => (
                  <tr
                    key={
                      student.student_id
                    }
                  >

                    {/* Student */}

                    <td>

                      <div className="student-name">

                        {student.photo ? (
                          <img
                            className="student-avatar"
                            src={student.photo}
                            alt={`${student.first_name} ${student.last_name}`}
                            style={{
                              objectFit: "cover",
                              display: "block",
                            }}
                          />
                        ) : (
                          <div className="student-avatar">
                            {student.first_name?.charAt(0).toUpperCase()}
                            {student.last_name?.charAt(0).toUpperCase()}
                          </div>
                        )}

                        <div>

                          <strong>
                            {
                              student.first_name
                            }{" "}

                            {student.middle_name
                              ? `${student.middle_name} `
                              : ""}

                            {
                              student.last_name
                            }
                          </strong>

                          <small>
                            {student.email ||
                              "No email"}
                          </small>

                        </div>

                      </div>

                    </td>

                    {/* Admission Number */}

                    <td>
                      {
                        student.admission_number
                      }
                    </td>

                    {/* Gender */}

                    <td>
                      {student.gender}
                    </td>

                    {/* Admission Date */}

                    <td>
                      {
                        student.admission_date ||
                        "—"
                      }
                    </td>

                    {/* Status */}

                    <td>

                      <span
                        className={`status-badge status-${student.current_status.toLowerCase()}`}
                      >
                        {
                          student.current_status
                        }
                      </span>

                    </td>

                    {/* Actions */}

                    <td>

                      <div className="table-actions">

                        <Link
                          className="btn btn-view"
                          to={`/students/${student.student_id}`}
                        >
                          View
                        </Link>

                        <PermissionGate
                          permissions={[
                            PERMISSIONS.STUDENTS,
                          ]}
                        >
                          <Link
                            className="btn btn-edit"
                            to={`/students/${student.student_id}/edit`}
                          >
                            Edit
                          </Link>
                        </PermissionGate>

                      </div>

                    </td>

                  </tr>
                ),
              )}

            </tbody>

          </table>
        )}

      </div>

      {/* ======================================================
          Pagination
      ====================================================== */}

      <div className="pagination">

        <button
          type="button"
          disabled={
            loading ||
            page <= 1
          }
          onClick={
            handlePreviousPage
          }
        >
          Previous
        </button>

        <span>
          Page {page} of{" "}
          {totalPages}
        </span>

        <button
          type="button"
          disabled={
            loading ||
            page >= totalPages
          }
          onClick={() =>
            handleNextPage(
              totalPages,
            )
          }
        >
          Next
        </button>

      </div>

    </section>
  );
}