export type Category =
  | "hardware"
  | "software"
  | "access"
  | "other";

export type Status =
  | "new"
  | "in_review"
  | "approved"
  | "fulfilled"
  | "rejected";

export interface TrackerRecord {
  title: string;
  description: string;
  owner: string;
  category: Category;
  status: Status;
}

export interface Issue {
  field: string;
  issue: string;
}

export interface Rejected {
  line: number;
  issues: Issue[];
}

export interface LoadResult {
  records: TrackerRecord[];
  rejected: Rejected[];
}

export interface Count<K extends string> {
  key: K;
  count: number;
}