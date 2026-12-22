import { ParseError } from "./errors.js";

export function parseRecords(text: string): Array<Record<string, string>> {
  const input = text.replace(/^\uFEFF/, "");
  if (input.length === 0) throw new ParseError("Empty CSV", 1);

  const rows: string[][] = [];
  let row: string[] = [];
  let field = "";
  let quoted = false;
  let afterQuote = false;
  let line = 1;
  let rowLine = 1;

  function finishField(): void {
    row.push(field);
    field = "";
    afterQuote = false;
  }

  function finishRow(): void {
    finishField();
    if (row.some((value) => value.trim() !== "")) rows.push(row);
    row = [];
    rowLine = line + 1;
  }

  for (let i = 0; i < input.length; i++) {
    const char = input[i];

    if (quoted) {
      if (char === '"') {
        if (input[i + 1] === '"') {
          field += '"';
          i++;
        } else {
          quoted = false;
          afterQuote = true;
        }
      } else {
        field += char;
        if (char === "\n") line++;
        else if (char === "\r" && input[i + 1] !== "\n") line++;
      }
      continue;
    }

    if (afterQuote && char !== "," && char !== "\n" && char !== "\r" && char !== " ") {
      throw new ParseError("Unexpected character after quote", line);
    }

    if (char === '"' && field.length === 0) {
      quoted = true;
    } else if (char === ",") {
      finishField();
    } else if (char === "\n" || char === "\r") {
      finishRow();
      if (char === "\r" && input[i + 1] === "\n") i++;
      line++;
      rowLine = line;
    } else if (!afterQuote) {
      if (char === '"') throw new ParseError("Quote inside unquoted field", line);
      field += char;
    }
  }

  if (quoted) throw new ParseError("Unterminated quoted field", rowLine);

  if (field.length > 0 || row.length > 0) {
    finishRow();
  }

  if (rows.length === 0) throw new ParseError("Missing header", 1);

  const headers = rows[0].map((header) => header.trim());
  if (headers.some((header) => header === "")) {
    throw new ParseError("Empty header", 1);
  }
  if (new Set(headers).size !== headers.length) {
    throw new ParseError("Duplicate header", 1);
  }

  return rows.slice(1).map((values, index) => {
    if (values.length !== headers.length) {
      throw new ParseError("Incorrect number of fields", index + 2);
    }

    return Object.fromEntries(headers.map((header, i) => [header, values[i]]));
  });
}