# SDC frontend (analyst ops console)

React 19 + Vite + TypeScript. Tests with Vitest + React Testing Library (jsdom).

```bash
npm install
npm run dev         # http://localhost:5173, proxies /api -> http://localhost:8000
npm test            # vitest run   (npm run test:watch for watch mode)
npm run lint        # eslint
npm run typecheck   # tsc
npm run build
```

Screens: **Breaks** (queue -> detail -> run copilot -> four-eyes approval panel) and
**SOP assistant** (cited Q&A). API types in `src/types/api.ts` mirror the backend pydantic models.
