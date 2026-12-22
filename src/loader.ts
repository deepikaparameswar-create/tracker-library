import type { LoadResult, Rejected } from "./types.js";
import { parseRecords } from "./parser.js";
import { validateRecord } from "./validator.js";
import { ValidationError, SourceError } from "./errors.js";

interface LoadOptions {
  retries?: number;
  timeoutMs?: number;
}

export async function loadRecords(
  source: () => Promise<string>,
  options: LoadOptions = {},
): Promise<LoadResult> {
  const retries = Math.max(0, Math.floor(options.retries ?? 0));
  let lastError: unknown;

  for (let attempt = 0; attempt <= retries; attempt++) {
    try {
      let timer: ReturnType<typeof setTimeout> | undefined;

      const sourcePromise = source();
      const text = options.timeoutMs === undefined
        ? await sourcePromise
        : await Promise.race([
            sourcePromise,
            new Promise<never>((_, reject) => {
              timer = setTimeout(
                () => reject(new Error("Source timeout")),
                options.timeoutMs,
              );
            }),
          ]);

      if (timer !== undefined) clearTimeout(timer);

      const rows = parseRecords(text);
      const records: LoadResult["records"] = [];
      const rejected: Rejected[] = [];

      rows.forEach((row, index) => {
        try {
          records.push(validateRecord(row));
        } catch (error) {
          if (error instanceof ValidationError) {
            rejected.push({ line: index + 2, issues: error.issues });
          } else {
            throw error;
          }
        }
      });

      return { records, rejected };
    } catch (error) {
      if (!(error instanceof Error) || error.name !== "ParseError") {
        lastError = error;
        if (attempt === retries) {
          throw new SourceError("Unable to load records", lastError);
        }
      } else {
        throw error;
      }
    }
  }

  throw new SourceError("Unable to load records", lastError);
}