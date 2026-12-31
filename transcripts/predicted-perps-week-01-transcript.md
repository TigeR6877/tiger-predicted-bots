# Tiger Steady Perps build transcript

make.fun bounty: https://make.fun/bounty/predicted-perps-week-01
Repository: https://github.com/TigeR6877/tiger-predicted-bots
Deadline: 2027-01-03 07:48 Beijing time

Approved and entered 2026-12-27; $100 prize pool, 25 paid places, entry fee $0.

## Session summary
Compiled 2026-12-31 from the repository README.md and STRATEGY.md. This is an AI session summary of the build decisions, not a verbatim chat log.

- Fresh predicted.gg agent created for this race, bound to the repository with PREDICTED.json at the repo root (Genesis Lock, zero pre-window fills).
- Asset purity: crypto perpetuals only; zero out-of-class fills.
- Strategy: gamma-10 MPPM sized, tiny diversified slices, capital preservation first; a small positive return with low variance is preferred over large swings, and MPPM > 0 is required for paid places.
- Sizing: total gross at most 20% of equity across 10-12 tiny slices; daily loss brake; stop adding if drawdown exceeds 1%; no leverage blow-up, no revenge trades.
- Fills: at least 10 fills inside the window, at least 80% of orders tagged mf1.<commit8>.<n> (aim 100%).
- Operations: scheduled GitHub Actions runs place/maintain orders and skip symbols already held; the API key lives only in GitHub Actions Secrets and is never committed to the repo or logs.
- Endgame: flatten / de-risk before the deadline to lock in a positive MPPM.
- Entry submission and wallet signing are performed by the owner personally; no signature is delegated.
