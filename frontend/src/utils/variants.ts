import type { BadgeProps } from "react-bootstrap";

type BadgeBg = NonNullable<BadgeProps["bg"]>;

export function getLevelVariant(level: string): BadgeBg {
  if (level === "critical") {
    return "danger";
  }

  if (level === "warning") {
    return "warning";
  }

  return "success";
}

export function getProcessingVariant(status: string): BadgeBg {
  if (status === "failed") {
    return "danger";
  }

  if (status === "processing") {
    return "warning";
  }

  if (status === "processed") {
    return "success";
  }

  return "secondary";
}

export function isFileProcessing(status: string) {
  return status === "uploaded" || status === "processing";
}
