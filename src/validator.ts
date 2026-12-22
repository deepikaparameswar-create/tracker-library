import type { Category, Status, TrackerRecord, Issue } from "./types.js";
import { ValidationError } from "./errors.js";

const categories: Category[] = ["hardware", "software", "access", "other"];
const statuses: Status[] = ["new", "in_review", "approved", "fulfilled", "rejected"];

export function validateRecord(raw: unknown): TrackerRecord {
  if (typeof raw !== "object" || raw === null || Array.isArray(raw)) {
    throw new ValidationError([{ field: "", issue: "wrong_type" }]);
  }

  const data = raw as Record<string, unknown>;
  const issues: Issue[] = [];
  const allowed = ["title", "description", "owner", "category", "status"];

  for (const key of Object.keys(data)) {
    if (!allowed.includes(key)) {
      issues.push({ field: key, issue: "unknown_field" });
    }
  }

  function getText(field: string, required: boolean, max: number): string {
    const value = data[field];

    if (value === undefined || value === null) {
      if (required) issues.push({ field, issue: "required" });
      return "";
    }

    if (typeof value !== "string") {
      issues.push({ field, issue: "wrong_type" });
      return "";
    }

    const trimmed = value.trim();

    if (required && trimmed.length === 0) {
      issues.push({ field, issue: "required" });
    } else if (field === "title" && trimmed.length < 3) {
      issues.push({ field, issue: "too_short" });
    }

    if (trimmed.length > max) {
      issues.push({ field, issue: "too_long" });
    }

    return trimmed;
  }

  const title = getText("title", true, 120);
  const description = getText("description", false, 2000);
  const owner = getText("owner", true, 80);

  const category = data.category;
  if (typeof category !== "string" || !categories.includes(category as Category)) {
    issues.push({ field: "category", issue: category === undefined ? "required" : "invalid_choice" });
  }

  const status = data.status === undefined ? "new" : data.status;
  if (typeof status !== "string" || !statuses.includes(status as Status)) {
    issues.push({ field: "status", issue: "invalid_choice" });
  }

  if (issues.length > 0) {
    throw new ValidationError(issues);
  }

  return {
    title,
    description,
    owner,
    category: category as Category,
    status: status as Status,
  };
}