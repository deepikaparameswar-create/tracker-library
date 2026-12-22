import { test } from "node:test";
import assert from "node:assert/strict";

import {
  parseRecords,
  validateRecord,
  aggregateBy,
  loadRecords,
  ParseError,
  ValidationError,
  SourceError,
} from "../src/index.js";

test("parse normal CSV", () => {
  assert.deepEqual(
    parseRecords("title,owner\nLaptop,Ana\n"),
    [{ title: "Laptop", owner: "Ana" }],
  );
});

test("parse quoted CSV", () => {
  assert.deepEqual(
    parseRecords('title,owner\n"Dock, 2-port","Ana ""A"" Lee"\n'),
    [{ title: "Dock, 2-port", owner: 'Ana "A" Lee' }],
  );
});

test("invalid CSV throws ParseError", () => {
  assert.throws(
    () => parseRecords("a,b\n1\n"),
    (error) => error instanceof ParseError && error.line === 2,
  );
});

test("validate valid record", () => {
  assert.deepEqual(
    validateRecord({
      title: " Laptop ",
      owner: "Ana",
      category: "hardware",
    }),
    {
      title: "Laptop",
      description: "",
      owner: "Ana",
      category: "hardware",
      status: "new",
    },
  );
});

test("validate invalid record", () => {
  assert.throws(
    () => validateRecord({ title: "ab", category: "tools" }),
    (error) => {
      assert.ok(error instanceof ValidationError);
      assert.ok(error.issues.some((i) => i.field === "title" && i.issue === "too_short"));
      assert.ok(error.issues.some((i) => i.field === "owner" && i.issue === "required"));
      assert.ok(error.issues.some((i) => i.field === "category" && i.issue === "invalid_choice"));
      return true;
    },
  );
});

test("aggregate records by status", () => {
  const records = [
    { title: "One", description: "", owner: "Ana", category: "hardware", status: "approved" },
    { title: "Two", description: "", owner: "Bob", category: "software", status: "new" },
    { title: "Three", description: "", owner: "Ana", category: "access", status: "approved" },
  ] as const;

  assert.deepEqual(
    aggregateBy(records, "status"),
    [
      { key: "approved", count: 2 },
      { key: "new", count: 1 },
    ],
  );
});

test("loadRecords wraps source failures", async () => {
  await assert.rejects(
    loadRecords(() => Promise.reject(new Error("down")), { retries: 1 }),
    (error) => error instanceof SourceError && error.cause instanceof Error && error.cause.message === "down",
  );
});

test("loadRecords separates valid and invalid rows", async () => {
  const result = await loadRecords(
    async () => "title,owner,category\nLaptop,Ana,hardware\nab,,tools\n",
  );

  assert.equal(result.records.length, 1);
  assert.equal(result.rejected.length, 1);
  assert.equal(result.rejected[0].line, 3);
});