// Curated moderator documentation, bundled from admin/content/*.md at build time.
const modules = import.meta.glob('../content/*.md', {
  query: '?raw',
  import: 'default',
  eager: true,
}) as Record<string, string>

export interface ResourceDoc {
  slug: string
  title: string
  raw: string
}

function toSlug(path: string): string {
  return path.split('/').pop()!.replace(/\.md$/, '')
}

function extractTitle(raw: string, fallback: string): string {
  const match = raw.match(/^#\s+(.+)$/m)
  return match ? match[1].trim() : fallback
}

export function listResources(): ResourceDoc[] {
  return Object.entries(modules)
    .map(([path, raw]) => {
      const slug = toSlug(path)
      return { slug, title: extractTitle(raw, slug), raw }
    })
    .sort((a, b) => a.title.localeCompare(b.title))
}

export function getResource(slug: string): ResourceDoc | undefined {
  return listResources().find(doc => doc.slug === slug)
}
