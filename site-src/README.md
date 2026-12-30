# Rebuild website

Run these commands in the site-src directory:

```sh
npm ci
npm run build
npm run check
```

Node.js and React generate HTML before publication. Python validates links, page semantics, legal copy, static assets and byte budgets. GitHub Pages serves the generated HTML from the main branch; no runtime backend or React browser bundle is required. Source contains only public website code.
