import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import fs from 'fs'
import path from 'path'
import type { Plugin } from 'vite'

// robots.txt and sitemap.xml differ per site (company / product); the organisation data is shared
function siteFiles(): Plugin {
  const mode = process.env.VITE_SITE_MODE === 'company' ? 'company' : 'product'
  const seoDir = path.resolve(import.meta.dirname, 'seo')
  return {
    name: 'nova-site-files',
    transformIndexHtml(html) {
      const data = fs.readFileSync(path.join(seoDir, 'organization.json'), 'utf-8')
      const json = JSON.stringify(JSON.parse(data)).replace(/</g, '\\u003c')
      return html.replace('</head>', `    <script type="application/ld+json">${json}</script>\n  </head>`)
    },
    generateBundle() {
      for (const file of ['robots.txt', 'sitemap.xml']) {
        this.emitFile({ type: 'asset', fileName: file, source: fs.readFileSync(path.join(seoDir, mode, file), 'utf-8') })
      }
    },
  }
}

export default defineConfig({
  plugins: [react(), siteFiles()],
  resolve: {
    alias: {
      '@': path.resolve(import.meta.dirname, './src'),
    },
  },
  server: {
    port: 3000,
    host: true,
  },
  preview: {
    host: '127.0.0.1',
    port: 3001,
    allowedHosts: ['novakai.net', 'www.novakai.net'],
  },
})
