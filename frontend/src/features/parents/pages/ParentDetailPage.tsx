import {
  useCallback,
  useEffect,
  useState,
} from "react";
import { Link } from "react-router-dom";
import { parentApi } from "../../../api/services/parentApi";
import { normalizeApiError } from "../../../api/error";
import PermissionGate from "../../../components/auth/PermissionGate";
import LoadingState from "../../../components/common/LoadingState";
import ErrorState from "../../../components/common/ErrorState";
import EmptyState from "../../../components/common/EmptyState";
import { PERMISSIONS } from "../../../constants/permissions";
import type { Parent } from "../../../types/parent";

export default function ParentsPage() {
  const [parents, setParents] = useState<Parent[]>([]);
  const [page, setPage] = useState(1);
  const [count, setCount] = useState(0);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const response = await parentApi.list({
        page,
        page_size: 20,
        ...(search ? { search } : {}),
      });

      setParents(response.results);
      setCount(response.count);
    } catch (err) {
      setError(normalizeApiError(err).message);
    } finally {
      setLoading(false);
    }
  }, [page, search]);

  useEffect(() => {
    // Backend data loading intentionally updates component state.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void load();
  }, [load]);

  const totalPages = Math.max(
    1,
    Math.ceil(count / 20),
  );

  return (
    <section>
      <div className="page-header">
        <div>
          <h1>Parents & Guardians</h1>
          <p>
            Manage parent records and student
            relationships.
          </p>
        </div>

        <PermissionGate
          permissions={[PERMISSIONS.STUDENTS]}
        >
          <Link
            className="btn btn-primary"
            to="/parents/new"
          >
            Add Parent
          </Link>
        </PermissionGate>
      </div>

      <div className="table-card parent-toolbar">
        <label htmlFor="parent-search">
          Search
        </label>

        <input
          id="parent-search"
          value={search}
          onChange={(e) => {
            setPage(1);
            setSearch(e.target.value);
          }}
          placeholder="Search parents..."
        />
      </div>

      {loading && <LoadingState />}

      {!loading && error && (
        <ErrorState message={error} />
      )}

      {!loading &&
        !error &&
        !parents.length && (
          <EmptyState message="No parents or guardians found." />
        )}

      {!loading &&
        !error &&
        parents.length > 0 && (
          <>
            <div className="table-card responsive-table">
              <table>
                <thead>
                  <tr>
                    <th>Name</th>
                    <th>Relationship</th>
                    <th>Phone</th>
                    <th>Email</th>
                    <th>Occupation</th>
                    <th>Emergency</th>
                    <th>Actions</th>
                  </tr>
                </thead>

                <tbody>
                  {parents.map((parent) => (
                    <tr key={parent.parent_id}>
                      <td>
                        <strong>
                          {parent.first_name}{" "}
                          {parent.last_name}
                        </strong>
                      </td>

                      <td>
                        {parent.relationship}
                      </td>

                      <td>
                        {parent.phone_number || "—"}
                      </td>

                      <td>
                        {parent.email || "—"}
                      </td>

                      <td>
                        {parent.occupation || "—"}
                      </td>

                      <td>
                        {parent.emergency_contact
                          ? "Yes"
                          : "No"}
                      </td>

                      <td>
                        <Link
                          className="table-action"
                          to={`/parents/${parent.parent_id}`}
                        >
                          View
                        </Link>{" "}

                        <PermissionGate
                          permissions={[
                            PERMISSIONS.STUDENTS,
                          ]}
                        >
                          <Link
                            className="table-action"
                            to={`/parents/${parent.parent_id}/edit`}
                          >
                            Edit
                          </Link>
                        </PermissionGate>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div className="pagination-bar">
              <span>
                {count} parent
                {count === 1 ? "" : "s"}
              </span>

              <div>
                <button
                  disabled={page <= 1}
                  onClick={() =>
                    setPage((current) => current - 1)
                  }
                >
                  Previous
                </button>

                <span>
                  Page {page} of {totalPages}
                </span>

                <button
                  disabled={page >= totalPages}
                  onClick={() =>
                    setPage((current) => current + 1)
                  }
                >
                  Next
                </button>
              </div>
            </div>
          </>
        )}
    </section>
  );
}