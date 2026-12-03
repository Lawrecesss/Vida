# Vida frontend

A Next.js UI for the demo backend: upload a video, choose outputs, run, preview
subtitles against the video and edit them cue by cue.

## Run

```bash
make up                          # from the repo root, with the backend
```

Natively, with the backend already running:

```bash
npm install
npm run dev                      # http://localhost:3000
npm run build
npm run lint
```

## API address

`NEXT_PUBLIC_API_URL` defaults to `http://localhost:8000/api/v1`. It is compiled
into the browser bundle, so it must be reachable from the browser, and changing
it requires a rebuild.

```bash
NEXT_PUBLIC_API_URL=https://api.example.com/api/v1 make up
```

## Stack and layout

Next.js 16, React 19, Tailwind v4 and shadcn/ui. Read `AGENTS.md` before using
Next.js APIs.

```
app/page.tsx        upload, options, run and results
app/components/     preview frame, output tabs, subtitle editor, theme
app/lib/            subtitle parsing and shared class recipes
app/globals.css     design tokens for both themes
components/ui/      shadcn primitives
```

Cancelling a run stops the browser listening to the stream. There is no separate
cancel endpoint.

## Conventions

- SDK logic stays in `../vida`.
- Define colours, spacing and radii as tokens in `globals.css`.
- Put class recipes used in several places in `app/lib/ui.ts`.
