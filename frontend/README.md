# THE ORACLE frontend

The frontend is a Vite + React MVP preview. The Talisman Studio provides six intention themes, twelve composition presets, local draft persistence, undo/redo, and a 1800 × 2400 PNG export.

## Local development

```sh
npm install
npm run dev
```

Open the URL Vite prints (normally `http://localhost:5173`). Without `VITE_API_BASE_URL`, recommendations use the deterministic allowlisted fallback and make no network request. The GitHub Pages production build is always mock-only, even if a `VITE_API_BASE_URL` value is accidentally present. Credentials never belong in the frontend.

## Verification

```sh
npm test
npm run build
```

The production build performs the TypeScript check before bundling. No frontend lint tool is configured; TypeScript, Vitest, and the production build are the release checks.

Cultural records and quotations shown in the studio remain draft/unreviewed. Artwork is prototype material with provenance and rights notes in the repository; it is not historical evidence or a claim of commercial clearance.

## GitHub Pages build

The repository workflow builds this directory with Vite's `/the-oracle/` base path and deploys it through GitHub Actions. It copies the built entry point to `404.html` so React Router direct links and refreshes continue to load. The online demo uses deterministic mock guidance and makes no backend or AI request.

## Release candidate container

Build and serve the static frontend reproducibly with:

```sh
docker build -t the-oracle-frontend:rc .
docker run --rm -p 8080:80 the-oracle-frontend:rc
```

The included Nginx configuration provides SPA fallback for direct links such as `/studio`. Set `VITE_API_BASE_URL` only to a server-side recommendation endpoint; never place an LLM key in frontend environment variables.
