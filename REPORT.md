# DexFi vaults: malicious upgrades signed through a 2-of-3 Safe (20 and 21 December 2026)

Independent review from public data. Times are UTC. "Measured" means read from the chain by the script in this repository; "reported" means taken from a source in section 9.

## 1. Summary

DexFi (also listed as DexFinance) runs liquidity vaults on several chains. On each chain the vaults share one upgrade point, a **beacon**. Whoever controls it can replace the code of every vault that uses it at once.

The beacons are controlled by a factory contract, and the factory is owned by a Safe that needs two of three signatures. From 20:47 on 20 December 2026 that Safe approved a series of upgrades on Base and Arbitrum. Vault assets then went to `0x4c14fe74cf97dce6d5e3b0a3508588c60d1a98bc`. We recovered the signers of each upgrade: **the same two owner keys signed all six malicious ones**. PandaSecurity had already shown this for the first five; we confirm it and extend it to the later events.

Two further points come from the chain and were not in the reports we read:

- Those same two keys also signed the transaction that began removing them from the Safe. DexFi says it replaced both accounts (reported), so its own team **still had both keys**. The keys were either copied, or used to sign something their holders did not understand.
- Arbitrum was fixed 23 minutes after Base, and the attacker's sender submitted another upgrade there **2 minutes and 33 seconds before the first signer was removed**.

| | |
|---|---|
| Severity | Critical |
| Loss | About $1.2 million (reported, Blockaid) |
| Class | Abuse of two multisig signatures; instant upgrades of shared code |
| Safe | `0x76e1736ea8cda4d0ed4923b8e119586716c5725f` |
| Attacker's sender | `0xfa959bbbf772fd5cbe56d840e68ab64820ea1d9f` |

## 2. Upgrades and signers

All measured. Times from 00:26:17 on are 21 December. Signer **S1** is `0x21f4dd6c491e04874f19f6bc4fc1a3d0e661ca39`; **S2** is `0x776e9df67667cb568f0e7951f74347fd985d615b`; **S3** is `0x6668a6c1309075eb513b6c555be95e8679d875b9`. New owners **N1** `0x801999a6654e03a158bdfb909dffe5f6c9644817` and **N2** `0x9dff54c6b45da1edaa5f331193e3fc01937c80cb`.

| Time | Chain | Action | Signed by | Transaction |
|---|---|---|---|---|
| 20:47:17 | Base | Upgrade | S1, S2 | `0x31e5a23307bb663c7e8da2da416cbba65c71659b793cf68a376ed0600f574fb4` |
| 20:49:47 | Arbitrum | Upgrade | S1, S2 | `0x07dd43e7d8b2fae5f34bed5ef03707fc9dd411b4edd1c03ba581234980f638c9` |
| 20:57:33 | Base | Upgrade | S1, S2 | `0x33226c64ef26243d10d7e9c4d23dd2ccaaa05d27d8f7771527a76a0bcddee217` |
| 21:02:40 | Arbitrum | Upgrade | S1, S2 | `0xbc8f28af3cd9b9d2ce9e85c4b3ef89c3d10ac2a111cabb109dc37bd7362c5396` |
| 22:25:58 | Base | Upgrade | S1, S2 | `0x96f9444133f7264e9e4f8039cdcd7828c1fc3640280c663fc16f01c71a229f72` |
| 00:26:17 | Base | S1 replaced by N1 | S1, S2 | `0xfcc27eb772436b0c299e57b004e03e5ef236580c3cad78501cc257533e844de9` |
| 00:28:49 | Base | S2 replaced by N2 | S2, N1 | `0xc846034039722c36e0d1cb9fad532f2648f331f654440c342eac241c238288fe` |
| 00:46:51 | Arbitrum | Upgrade, by the attacker's sender | S1, S2 | `0xaea42b37143e30777fb4aeaada0776a2e602ce96fc7e3850ae1456ed7f32b116` |
| 00:49:24 | Arbitrum | S1 replaced by N1 | S1, S2 | `0xbdc476e915d06bb289231e976f0bad115d0d53dfe655080e91a711fb68aaf932` |
| 00:50:56 | Arbitrum | S2 replaced by N2 | S2, N1 | `0x9a13eeee8a9e02a77dc69f9f9e7c774eea9df08178314b605868f3b68d33ac07` |
| 01:26:31 | Base | Upgrade, probably the repair | S3, N1 | `0x429e2f5a3fc677fa7f6a103172624656020777405a77e85c23150d54bb1d59d3` |
| 01:29:55 | Arbitrum | Upgrade, probably the repair | S3, N1 | `0xfc24a986c502a52c1f46f990f30bc452d10dd047a5b5b80c6ea3aa59ba9841cf` |

We read the last two as the team's repair, because S3 never signed a malicious upgrade and the sender was a new owner. DexFi announced at 01:46 that both signing accounts had been replaced on five networks (reported by The Crypto Times), which fits.

The table covers the two vault beacons. The same Safe was used for other actions too. The Crypto Times reports one more transaction by the attacker's sender on Base at 00:03:31, changing the code used by 12 contracts, and a pause of the managing contract at 01:27:12. We did not examine those two.

The attacker kept working control for **3 hours 39 minutes on Base** and **almost 4 hours on Arbitrum**. The Ethereum Safe has the same owners now; we did not trace when it was changed.

## 3. What was taken

One example, `0x471688e5fd9eba8fce53f3d012dc05d6213e5a7af0403ff6bb0a0fdc83d84487` (Base, 20:54:38), sent 17.07 WETH and at least a dozen smaller tokens to the receiver in a single call.

Measured receipts on Base, for four major tokens only, between about 20:21 and 23:41:

| Token | Amount | Transactions |
|---|---:|---:|
| WETH | 87.4598 | 23 |
| USDC | 2,396.15 | 13 |
| AERO | 312.74 | 2 |
| cbBTC | 0.00742523 | 8 |

This is a partial figure, not the total loss. Reported: about 736.3 ETH had been gathered on Ethereum by 21:13, and most of it had later moved on. Before the first upgrade, at 20:33, the same Safe also redirected the treasury's fees to the receiver and added the attacker's sender to the keeper contract.

## 4. Root cause

1. **Two signatures were enough, and the attacker had both.** DexFi says it is treating both signing accounts as compromised (reported). How is not known: the keys may have been stolen, or the holders may have been deceived into signing. The attacker's sender obtained both signatures again at 00:46:51, after the response had begun on Base. That makes deception alone less likely but does not exclude it.
2. **Upgrades took effect at once.** The Safe called the factory's `updateVaultConfig` function (reported), and the beacon changed in the same transaction. There was no delay in which users or the third signer could react.
3. **One beacon controlled many vaults**, so one transaction changed the code of every vault attached to it.

The upgrade and vault contracts did what they were designed to do. No coding bug was needed.

## 5. Findings

| # | Severity | Finding |
|---|---|---|
| 1 | Critical | Two signatures gave full control of the shared vault code |
| 2 | Critical | No time delay on beacon upgrades |
| 3 | High | The response went chain by chain; Arbitrum stayed exposed after Base was secured |
| 4 | High | The first malicious upgrade was visible seven minutes before the example drain, with no automatic pause |
| 5 | Medium | The signers were not independent in practice, since the attacker obtained two signatures together, repeatedly |

## 6. Response

Replacing the signers was the right step and it ended the attacker's control. It could have been quicker: all chains can be prepared together and executed within a minute of each other. The Arbitrum upgrade at 00:46:51 happened 18 minutes after Base was already secure.

## 7. Recommendations

1. Put a time delay of at least 24 hours between approving and executing an upgrade, with a separate guardian who can cancel.
2. Use at least 3-of-5 signers, on hardware wallets, held by different people on different devices.
3. Split vaults across several beacons, or let users opt in to upgrades.
4. Keep a signed, tested plan for rotating signers on every chain at the same time.
5. Alert on every `Upgraded` event that was not scheduled, and pause deposits and withdrawals automatically.
6. Users should revoke token approvals to the affected vaults.

## 8. Limits of this review

- The total loss was not measured. The table covers one chain, four tokens and one time window.
- The malicious code was not decompiled, and how the two signatures were obtained is unknown.
- Robinhood Chain is reported to be affected and was not examined.
- No claim is made about who controls any address, or that any key holder acted improperly.

## 9. Sources

- PandaSecurity, <https://dev.to/pandasecurity/dexfi-exploit-safe-signed-beacon-upgrades-drain-lp-vaults-5f4c>
- The Crypto Times, <https://www.cryptotimes.io/2026/12/21/dexfi-hack-over-1-2m-reportedly-drained-aave-position-unaffected/>
- Blockaid, <https://x.com/blockaid_/status/2134758938729906301>
- DefiLlama hacks list, <https://defillama.com/hacks>
- Base, Arbitrum and Ethereum public nodes
