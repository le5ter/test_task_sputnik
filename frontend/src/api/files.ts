import type { FileItem } from "@/types/file";
import type { PaginatedResponse, PaginationParams } from "@/types/pagination";
import { getApiUrl, parseError } from "./client";

function buildQuery(params: PaginationParams) {
  return `?limit=${params.limit}&offset=${params.offset}`;
}

export async function fetchFiles(params: PaginationParams) {
  const response = await fetch(getApiUrl(`/files${buildQuery(params)}`), {
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error(await parseError(response));
  }

  return (await response.json()) as PaginatedResponse<FileItem>;
}

export async function uploadFile(title: string, file: File) {
  const formData = new FormData();
  formData.append("title", title);
  formData.append("file", file);

  const response = await fetch(getApiUrl("/files"), {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    throw new Error(await parseError(response));
  }

  return (await response.json()) as FileItem;
}

export async function updateFile(fileId: string, title: string) {
  const response = await fetch(getApiUrl(`/files/${fileId}`), {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title }),
  });

  if (!response.ok) {
    throw new Error(await parseError(response));
  }

  return (await response.json()) as FileItem;
}

export async function deleteFile(fileId: string) {
  const response = await fetch(getApiUrl(`/files/${fileId}`), {
    method: "DELETE",
  });

  if (!response.ok) {
    throw new Error(await parseError(response));
  }
}

export function getDownloadUrl(fileId: string) {
  return getApiUrl(`/files/${fileId}/download`);
}
