# DexFi vaults: malicious upgrades signed through a 2-of-3 Safe (20 and 21 December 2026)

Two signatures were enough to replace the code of every vault on a chain. An independent review from public data, with a read-only script that reproduces the on-chain evidence.

| | |
|---|---|
| What happened | Six malicious beacon upgrades on Base and Arbitrum, all signed by the same two Safe owners, sent vault assets to one address |
| Loss | About $1.2 million (reported by Blockaid) |
| Root cause | The attacker obtained two of three signatures (stolen keys or deceived signers, not known), and upgrades had no time delay |
| New here | The same two keys also signed their own removal, and Arbitrum was upgraded again 18 minutes after Base was secured |

- **[REPORT.md](REPORT.md)**: the full report, with timeline, evidence, root cause, findings and recommendations.
- **[evidence/](evidence/)**: the script's output (`evidence.json`, `run.log`).
- **[scripts/](scripts/)**: the script.

## Reproduce

Python 3.8 or later, standard library only. It takes about a minute.

```bash
python3 scripts/collect.py
```

The script only sends read requests to Base, Arbitrum and Ethereum public nodes. It signs and sends no transaction. Balances and other live values change over time, and free public nodes sometimes limit requests; if that happens, run it again.

## Notes

- The measured token table is partial: one chain, four tokens, one time window.
- Times are UTC. The report marks which facts were measured on-chain and which were only reported by others.
- No claim is made about the identity of any person behind any address.
