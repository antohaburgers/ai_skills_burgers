---
name: github-deploy
description: Configure or verify GitHub Pages builds, Actions and published static assets. Use when Pages paths, caching or deployment behavior matter. Skip for unrelated hosting and ordinary GitHub code review.
---

# Github deploy

1. Confirm Pages source and public URL, project vs user site or custom domain, build command and output directory. Set the framework base path to match. Verify asset URLs and direct navigation to deep links; use a hosting-compatible routing or fallback strategy.
2. Build cleanly, serve the artifact under the same prefix and inspect generated HTML and asset requests. For an Actions deployment use the official Pages artifact workflow, restrict permissions to the jobs that need them and use github-pages environment controls.
3. Obtain authorization before triggering publication or pushing changes that automatically publish. After publication check the Actions run, deployed revision and actual Pages URL. Inspect status and content of representative assets and deep links.
4. If fresh and returning visits differ, compare headers, cache keys and the active Service Worker scope/version. Test the update path in an existing browser profile as well as a fresh one. Document expected cache turnover and evidence for the published revision.
