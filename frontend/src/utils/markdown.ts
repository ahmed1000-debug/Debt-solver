/** A tiny, safe Markdown subset for assistant replies: paragraphs, **bold**, and lists.
 * Input is HTML-escaped first, so the result can be used with v-html. */

const ESCAPES: Record<string, string> = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }
const BULLET = /^\s*[-*•]\s+(.*)$/
const NUMBERED = /^\s*\d+[.)]\s+(.*)$/
const RULE = /^\s*(-{3,}|\*{3,}|_{3,})\s*$/
const HEADING = /^\s*#{1,6}\s+(.*)$/

function escapeHtml(text: string): string {
  return text.replace(/[&<>"]/g, (char) => ESCAPES[char])
}

function inline(text: string): string {
  return escapeHtml(text).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
}

export function renderMarkdown(text: string): string {
  const html: string[] = []
  let list: 'ul' | 'ol' | null = null
  let paragraph: string[] = []

  const flushParagraph = () => {
    if (paragraph.length) html.push(`<p>${paragraph.map(inline).join('<br>')}</p>`)
    paragraph = []
  }
  const closeList = () => {
    if (list) html.push(`</${list}>`)
    list = null
  }

  for (const line of text.split('\n')) {
    if (!line.trim()) {
      flushParagraph()
      closeList()
      continue
    }
    const heading = HEADING.exec(line)
    if (RULE.test(line) || heading) {
      flushParagraph()
      closeList()
      html.push(heading ? `<h4>${inline(heading[1])}</h4>` : '<hr>')
      continue
    }
    const bullet = BULLET.exec(line)
    const numbered = NUMBERED.exec(line)
    const match = bullet ?? numbered
    if (!match) {
      closeList()
      paragraph.push(line)
      continue
    }
    flushParagraph()
    const kind = bullet ? 'ul' : 'ol'
    if (list !== kind) {
      closeList()
      html.push(`<${kind}>`)
      list = kind
    }
    html.push(`<li>${inline(match[1])}</li>`)
  }
  flushParagraph()
  closeList()
  return html.join('')
}
