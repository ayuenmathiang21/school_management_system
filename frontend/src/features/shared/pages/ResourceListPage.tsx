import {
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

export interface ResourceListPageProps {
  title: string;
  description: string;
  endpoint: string;
  searchable?: boolean;
}

function formatValue(value: unknown): string {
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

export default function ResourceListPage({
  title,
  description,
  endpoint,
  searchable = true,
}: ResourceListPageProps) {
  const [rows, setRows] = useState<
    Record<string, unknown>[]
  >([]);

  const [loading, setLoading] =
    useState(true);

  const [error, setError] =
    useState("");

  const [search, setSearch] =
    useState("");

  const [debouncedSearch, setDebouncedSearch] =
    useState("");

  useEffect(() => {
    const timer = window.setTimeout(
      () =>
        setDebouncedSearch(
          search.trim(),
        ),
      300,
    );

    return () =>
      window.clearTimeout(timer);
  }, [search]);

  const load = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const response =
        await apiClient.get(endpoint, {
          params: debouncedSearch
            ? {
                search: debouncedSearch,
              }
            : undefined,
        });

      const data = response.data;

      setRows(
        Array.isArray(data)
          ? data
          : (data?.results ?? []),
      );
    } catch (errorResponse) {
      setError(
        normalizeApiError(
          errorResponse,
        ).message,
      );
    } finally {
      setLoading(false);
    }
  }, [endpoint, debouncedSearch]);

  useEffect(() => {
    // Backend resource loading intentionally updates component state.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void load();
  }, [load]);

  const columns = useMemo(
    () =>
      rows.length
        ? Object.keys(rows[0]).slice(
            0,
            8,
          )
        : [],
    [rows],
  );

  return (
    <section>
      <div className="page-header">
        <div>
          <h1>{title}</h1>
          <p>{description}</p>
        </div>
      </div>

      {searchable && (
        <div
          className="table-card"
          style={{ marginBottom: 16 }}
        >
          <label
            htmlFor={`${title}-search`}
          >
            Search
          </label>

          <input
            id={`${title}-search`}
            value={search}
            onChange={(event) =>
              setSearch(
                event.target.value,
              )
            }
            placeholder={`Search ${title.toLowerCase()}...`}
          />
        </div>
      )}

      {loading && <LoadingState />}

      {!loading && error && (
        <ErrorState message={error} />
      )}

      {!loading &&
        !error &&
        !rows.length && (
          <EmptyState
            message={`No ${title.toLowerCase()} found.`}
          />
        )}

      {!loading &&
        !error &&
        rows.length > 0 && (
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
                </tr>
              </thead>

              <tbody>
                {rows.map(
                  (row, index) => (
                    <tr
                      key={String(
                        row.id ?? index,
                      )}
                    >
                      {columns.map(
                        (column) => (
                          <td
                            key={column}
                          >
                            {formatValue(
                              row[
                                column
                              ],
                            )}
                          </td>
                        ),
                      )}
                    </tr>
                  ),
                )}
              </tbody>
            </table>
          </div>
        )}
    </section>
  );
}