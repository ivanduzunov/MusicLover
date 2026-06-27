# MusicLover Frontend

Frontend application for MusicLover built with React, TypeScript, and Vite.

## Stack

- React + TypeScript
- Vite
- React Router
- Vitest + React Testing Library + jsdom

## Development

From this folder:

```bash
npm install
npm run dev
```

Default dev URL:
- http://localhost:5173

## Available Scripts

- npm run dev: start development server
- npm run build: type-check and production build
- npm run lint: run ESLint
- npm run preview: preview production build
- npm run test: run unit tests once
- npm run test:watch: run tests in watch mode

## Testing

Frontend tests are mock-driven and do not require a running backend.

Current test coverage includes:
- Service layer behavior and request handling
- Auth context state transitions and edge cases
- Protected route behavior for loading/guest/authenticated states

Run tests from this folder:

```bash
npm run test
```

Run tests from repository root:

```bash
npm --prefix /Users/ivanuzunov/Projects/MusicLover/frontend run test
```

## Quality Workflow

A frontend workflow skill is included at repository level to enforce test runs after frontend changes:
- .github/skills/frontend-test-gate/

For full project setup and architecture details, see the root README.
