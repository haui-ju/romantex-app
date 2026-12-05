export function resolveImageUrl(path: string, imagesUrl?: string): string {
  if (!imagesUrl || /^https?:\/\//.test(path)) return path;
  return `${imagesUrl}/${path.replace(/^\//, "")}`;
}
