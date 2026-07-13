"use client";

import { useCallback, useEffect, useState } from "react";
import { deleteFile, fetchFiles, updateFile, uploadFile } from "@/api/files";
import type { FileItem } from "@/types/file";
import { isFileProcessing } from "@/utils/variants";

const PAGE_SIZE = 10;

export function useFiles() {
  const [files, setFiles] = useState<FileItem[]>([]);
  const [total, setTotal] = useState(0);
  const [offset, setOffset] = useState(0);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async (silent = false) => {
    if (!silent) {
      setIsLoading(true);
    }
    setError(null);

    try {
      const data = await fetchFiles({ limit: PAGE_SIZE, offset });
      setFiles(data.items);
      setTotal(data.total);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Произошла ошибка");
    } finally {
      if (!silent) {
        setIsLoading(false);
      }
    }
  }, [offset]);

  useEffect(() => {
    void load();
  }, [load]);

  useEffect(() => {
    const hasProcessing = files.some((file) =>
      isFileProcessing(file.processing_status),
    );

    if (!hasProcessing) {
      return;
    }

    const timer = setInterval(() => {
      void load(true);
    }, 5000);

    return () => clearInterval(timer);
  }, [files, load]);

  async function handleUpload(title: string, file: File) {
    setError(null);
    await uploadFile(title, file);
    setOffset(0);
    await load();
  }

  async function handleUpdate(fileId: string, title: string) {
    setError(null);
    await updateFile(fileId, title);
    await load(true);
  }

  async function handleDelete(fileId: string) {
    setError(null);
    await deleteFile(fileId);
    await load();
  }

  return {
    files,
    total,
    offset,
    pageSize: PAGE_SIZE,
    isLoading,
    error,
    setOffset,
    reload: () => load(),
    handleUpload,
    handleUpdate,
    handleDelete,
  };
}
