# Tool Configuration & API Keys

> **Updated:** 2026-09-30 (overnight key-harvest run) — full account ledger:
> `~/intel-vault\harvest_results.json`
> Usage rules for agents: `~/intel-vault\SUBFINDER_USAGE.md`

## 1. Active Services & Limits

*   **SecurityTrails** (12 keys, pooled) - ~19.4K requests/month. 2 keys exhausted until next monthly reset.
*   **VirusTotal** (4 keys, pooled) - 500/day **per key** = 2,000/day pooled. 4/min per key.
*   **ProjectDiscovery Cloud / PDCP** (4 keys) - powers asnmap + pdcp-enabled tools.
*   **Chaos** (same 4 keys) - public subdomain dataset.
*   **urlscan.io** (3 keys) - URL scan lookups.
*   **Shodan** (Key: `Ugq...y5`, plan: `dev`) - ⚠️ **PROTECTED**: 100 query credits ONLY
    (1 credit = 1 domain lookup). NOT in the default provider config. Lives in
    `~/shodan_premium.yaml` (server) / `~\shodan_premium.yaml` (local).
    Use ONLY on explicit user request: `subfinder -d <target> -pc ~/shodan_premium.yaml -s shodan`
*   **GitHub** (Token: `ghp_REDACTED`, user `your-github-user`) - repo scraping. Full scopes — treat carefully.
*   **Censys** - ❌ NO keys (all account attempts failed: invalid-format / CF blocks). Old key `cen...n1` is stale. Re-attempt later.
*   **BinaryEdge** - ❌ service shut down (acquired by Coalition).
*   **OTX** - works keyless via subfinder's alienvault source.

## 2. Configuration Files

### subfinder — THE single source of truth (keys live HERE, not in this doc)
*   Server: `researcher@recon-host.example:~/.config/subfinder/provider-config.yaml`
*   Local:  `~\.config\subfinder\provider-config.yaml`
*   Both kept identical. Current sections: `securitytrails:` 12 · `virustotal:` 4 ·
    `pdcp:` 4 · `chaos:` 4 · `urlscan:` 3 · `shodan:` 0 (premium separate) · `github:` 1
*   Default run (`subfinder -d target`) uses ALL sections above + free sources. Never touches the Shodan dev key.

### Agent rules
*   See `bi_zone/SUBFINDER_USAGE.md` — never append keys to the yaml with awk (rewrote it whole instead);
    verify config parses with `subfinder -d hackerone.com -s crtsh` (exit 0).

## 3. Shell Environment Variables (WIP — no WSL distro installed yet)

```bash
export VT_API_KEY=<pick from provider-config virustotal:>
export SECURITYTRAILS_API_KEY=<pick from securitytrails:>
export PDCP_API_KEY=<pick from pdcp:>
export CHAOS_KEY=<same as pdcp>
export GITHUB_TOKEN=ghp_...VyR
# SHODAN_API_KEY: only in premium shells, see rule above
```
