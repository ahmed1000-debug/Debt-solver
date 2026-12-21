import { describe, expect, it } from 'vitest'

import { renderMarkdown } from '@/utils/markdown'

describe('renderMarkdown', () => {
  it('escapes HTML so replies cannot inject markup', () => {
    const html = renderMarkdown('<img src=x onerror=alert(1)> & **safe**')
    expect(html).not.toContain('<img')
    expect(html).toContain('&lt;img')
    expect(html).toContain('&amp;')
    expect(html).toContain('<strong>safe</strong>')
  })

  it('renders paragraphs, line breaks and bold', () => {
    expect(renderMarkdown('one\ntwo\n\nthree')).toBe('<p>one<br>two</p><p>three</p>')
  })

  it('renders bullet and numbered lists, also right after a sentence', () => {
    expect(renderMarkdown('Items:\n- a\n- b')).toBe('<p>Items:</p><ul><li>a</li><li>b</li></ul>')
    expect(renderMarkdown('1. a\n2. b')).toBe('<ol><li>a</li><li>b</li></ol>')
  })

  it('renders headings and rules the model sometimes writes', () => {
    expect(renderMarkdown('---\n### Summary')).toBe('<hr><h4>Summary</h4>')
  })

  it('returns nothing for empty text', () => {
    expect(renderMarkdown('  \n\n ')).toBe('')
  })
})
