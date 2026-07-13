const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export function getApiUrl(path: string) {
  return `${API_URL}${path}`;
}

export async function parseError(response: Response): Promise<string> {
  try {
    const data = (await response.json()) as {
      detail?: string | { msg: string }[];
    };

    if (typeof data.detail === "string") {
      return data.detail;
    }

    if (Array.isArray(data.detail)) {
      return data.detail.map((item) => item.msg).join(", ");
    }
  } catch {
    // ignore parse errors
  }

  return `Ошибка ${response.status}`;
}
