/** Resolve a public asset beneath Vite's configured base path. */
export function publicAssetPath(path: string): string {
  if (!path || /^(?:https?:|data:|blob:)/u.test(path)) return path;
  const base = import.meta.env.BASE_URL || "/";
  return `${base.replace(/\/$/u, "")}/${path.replace(/^\/+/, "")}`;
}
