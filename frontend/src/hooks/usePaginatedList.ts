import { useCallback, useEffect, useState } from "react";
import type { CrudService } from "../api/crud";
import type { QueryParams } from "../types/api";
import { normalizeApiError } from "../api/error";

export function usePaginatedList<T>(service: Pick<CrudService<T>, "list">, initialParams: QueryParams = {}) {
  const [params, setParams] = useState<QueryParams>({ page: 1, ...initialParams });
  const [state, setState] = useState({ data: [] as T[], count: 0, next: null as string | null, previous: null as string | null, loading: true, error: null as string | null });

  const load = useCallback(async (nextParams = params) => {
    setState((current) => ({ ...current, loading: true, error: null }));
    try {
      const response = await service.list(nextParams);
      setState({ data: response.results, count: response.count, next: response.next, previous: response.previous, loading: false, error: null });
    } catch (error) {
      setState((current) => ({ ...current, loading: false, error: normalizeApiError(error).message }));
    }
  }, [params, service]);

  useEffect(() => { void load(); }, [load]);

  const updateParams = (changes: QueryParams) => setParams((current) => ({ ...current, ...changes, page: changes.page ?? 1 }));
  return { ...state, params, setParams: updateParams, reload: () => load() };
}
