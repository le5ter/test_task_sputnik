import type { AlertItem } from "@/types/alert";
import type { PaginatedResponse, PaginationParams } from "@/types/pagination";
import { getApiUrl, parseError } from "./client";

export async function fetchAlerts(params: PaginationParams) {
  const response = await fetch(
    getApiUrl(`/alerts?limit=${params.limit}&offset=${params.offset}`),
    { cache: "no-store" },
  );

  if (!response.ok) {
    throw new Error(await parseError(response));
  }

  return (await response.json()) as PaginatedResponse<AlertItem>;
}
