# Proxy Desk data (2026-12-24)

Two files for `arp voting load-demo` (ARPv2 spec `proxy-desk-rules-builder`, slice 3), for the two meetings of the voting demo set:

- `committees.json`: the committee that answers for the environment at Kinder Morgan (EHS Committee, chair and members) and at Nucor
  (Governance and Nominating Committee, chair), each with a quote taken word for word from the proxy statement.
- `figures.json`: CEO pay and shareholder return of the last years from the tags of each proxy statement, revenue and income from the SEC
  company facts (read on 2026-12-24), the newest 10-Q quarter, and page and quote of the three values that become facts. A value the SEC
  does not tag is `null` (Nucor: operating income).

The loader reads them from its folder, `data/voting/proxy_2026/` of the ARPv2 repo, next to `documents.json` and the statements; these
copies are the same files so a data pack can carry them. A meeting that has committees or figures stored keeps them: `load-demo` writes only
where nothing is stored.
