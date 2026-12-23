import { defineConfig } from 'vitepress'

const url = 'https://clouds.duotronic.dev'
const description = 'A cloud map of the whole Earth with real satellite passes over both poles, rebuilt every three hours and free to download.'

export default defineConfig({
  lang: 'en',
  title: 'Cloudy Marble',
  description,
  appearance: 'force-dark',
  cleanUrls: true,
  srcExclude: ['README.md'],
  sitemap: { hostname: url },
  // The maps are added at deploy time, so they aren't pages VitePress can check.
  ignoreDeadLinks: [/^\/images\//],
  head: [
    ['link', { rel: 'icon', href: '/favicon.svg', type: 'image/svg+xml' }],
    ['meta', { name: 'theme-color', content: '#000000' }],
    ['meta', { property: 'og:type', content: 'website' }],
    ['meta', { property: 'og:image', content: `${url}/og.jpg` }],
    ['meta', { name: 'twitter:card', content: 'summary_large_image' }]
  ],
  transformPageData(page) {
    const path = page.relativePath.replace(/(^|\/)index\.md$/, '$1').replace(/\.md$/, '')
    const title = page.frontmatter.layout === 'page' && !path ? 'Cloudy Marble' : page.title
    ;(page.frontmatter.head ??= []).push(
      ['link', { rel: 'canonical', href: `${url}/${path}` }],
      ['meta', { property: 'og:url', content: `${url}/${path}` }],
      ['meta', { property: 'og:title', content: title }],
      ['meta', { property: 'og:description', content: page.description || description }]
    )
  },
  themeConfig: {
    nav: [
      { text: 'Map', link: '/map' },
      { text: 'Download', link: '/download' },
      { text: 'Docs', link: '/docs/', activeMatch: '^/docs/' }
    ],
    sidebar: {
      '/docs/': [
        {
          text: 'The map',
          items: [
            { text: 'How it works', link: '/docs/' },
            { text: 'Satellites and data', link: '/docs/sources' },
            { text: 'Layers', link: '/docs/layers' },
            { text: 'Blending the seams', link: '/docs/blending' },
            { text: 'Known limits', link: '/docs/limits' }
          ]
        },
        {
          text: 'Using it',
          items: [
            { text: 'Recipes', link: '/docs/use' },
            { text: 'Live status', link: '/docs/status' },
            { text: 'Run it yourself', link: '/docs/run' },
            { text: 'Credits and terms', link: '/docs/credits' }
          ]
        }
      ]
    },
    socialLinks: [{ icon: 'github', link: 'https://github.com/adejong5/cloudy-marble' }],
    outline: [2, 3],
    search: { provider: 'local' },
    docFooter: { prev: 'Previous', next: 'Next' }
  }
})
