"use client";

import { useCallback, useEffect, useState } from "react";
import { fetchAlerts } from "@/api/alerts";
import type { AlertItem } from "@/types/alert";

const PAGE_SIZE = 10;

export function useAlerts(reloadToken = 0) {
  const [alerts, setAlerts] = useState<AlertItem[]>([]);
  const [total, setTotal] = useState(0);
  const [offset, setOffset] = useState(0);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setIsLoading(true);
    setError(null);

    try {
      const data = await fetchAlerts({ limit: PAGE_SIZE, offset });
      setAlerts(data.items);
      setTotal(data.total);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Произошла ошибка");
    } finally {
      setIsLoading(false);
    }
  }, [offset, reloadToken]);

  useEffect(() => {
    void load();
  }, [load]);

  return {
    alerts,
    total,
    offset,
    pageSize: PAGE_SIZE,
    isLoading,
    error,
    setOffset,
    reload: load,
  };
}
