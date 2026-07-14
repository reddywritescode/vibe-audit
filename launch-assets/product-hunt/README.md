# Product Hunt Launch Kit

Tagline: You vibe-coded it. Audit it before the internet does.

Gallery:

1. Hero and big score dial: 41/100.
2. Terminal findings table.
3. Shareable HTML scorecard.
4. `AGENTS-fix-plan.md` to pull request.
5. GitHub Action gating a deploy.

Demo script, 45 seconds:

Scan a deliberately vulnerable demo URL, show the critical secret finding, generate a fix plan, run an agent against the plan, re-scan, and show the score moving above 90.

First comment:

I built Vibe Audit because the fastest way to ship now is also the fastest way to leak a live key or publish a data table. Repo scanners help after source access, but builders and agencies often need to audit the deployed URL first. This is open-source, local-first, and designed to hand fixes directly to the coding agent you already use.

Seed issues:

- Authenticated scan support.
- Netlify and Vercel platform fingerprints.
- More RLS providers.
- SARIF output.
- `--serve` mode.
