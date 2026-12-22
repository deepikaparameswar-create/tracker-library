
# Record Management UI

A React and TypeScript application for managing team asset and access requests.

## Features

- View records in a table
- Search records
- Filter by status and category
- Sort records
- Pagination
- Create new records
- Edit existing records
- View record details
- Update record status
- Responsive layout

## Tech Stack

- React
- TypeScript
- Vite
- CSS

## Run It

Install dependencies:

```bash
npm install
```

Start development server:

```bash
npm run dev
```

TypeScript check:

```bash
npx tsc --noEmit
```

Build:

```bash
npm run build
```

## Decisions

- Used React components to organize the UI.
- Used TypeScript for type safety.
- Used React useState to manage UI state.
- Used an in-memory service for record operations.
- Used CSS media queries for responsive design.

## Known Gaps

- Data is stored in memory and resets when the application restarts.
- Backend API integration will be added later.
- Authentication is not implemented.
