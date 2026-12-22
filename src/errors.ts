import type { Issue } from "./types.js";

export class AppError extends Error {
  constructor(message: string, public readonly code: string) {
    super(message);
    this.name = new.target.name;
    Object.setPrototypeOf(this, new.target.prototype);
  }
}

export class ParseError extends AppError {
  constructor(message: string, public readonly line: number) {
    super(message, "parse_error");
  }
}

export class ValidationError extends AppError {
  constructor(public readonly issues: Issue[]) {
    super("Record validation failed", "validation_error");
  }
}

export class SourceError extends AppError {
  constructor(message: string, public readonly cause?: unknown) {
    super(message, "source_error");
  }
}