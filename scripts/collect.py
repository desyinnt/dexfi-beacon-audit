"""DexFi: list the beacon upgrades, recover who signed each Safe transaction, show the drain."""
from common import *

SAFE = "0x76e1736ea8cda4d0ed4923b8e119586716c5725f"
RECEIVER = "0x4c14fe74cf97dce6d5e3b0a3508588c60d1a98bc"
UPGRADED = "0xbc7cd75a20ee27fd9adebab32cf741fd3cca2f94a4d07bd8c2e1ad5bd6a5b3a5"[:10]
SUCCESS = "0x442e715f626346e8c54381002da614f62bee8d27386535b2521ec8540898556e"
UPGRADES = [("base", h) for h in (
    "0x31e5a23307bb663c7e8da2da416cbba65c71659b793cf68a376ed0600f574fb4",
    "0x33226c64ef26243d10d7e9c4d23dd2ccaaa05d27d8f7771527a76a0bcddee217",
    "0x96f9444133f7264e9e4f8039cdcd7828c1fc3640280c663fc16f01c71a229f72",
    "0x429e2f5a3fc677fa7f6a103172624656020777405a77e85c23150d54bb1d59d3")] + [("arb", h) for h in (
    "0x07dd43e7d8b2fae5f34bed5ef03707fc9dd411b4edd1c03ba581234980f638c9",
    "0xbc8f28af3cd9b9d2ce9e85c4b3ef89c3d10ac2a111cabb109dc37bd7362c5396",
    "0xaea42b37143e30777fb4aeaada0776a2e602ce96fc7e3850ae1456ed7f32b116",
    "0xfc24a986c502a52c1f46f990f30bc452d10dd047a5b5b80c6ea3aa59ba9841cf")]
ADDED = "0x" + keccak(b"AddedOwner(address)").hex()
REMOVED = "0x" + keccak(b"RemovedOwner(address)").hex()
SWAPS = [("base", "0xfcc27eb772436b0c299e57b004e03e5ef236580c3cad78501cc257533e844de9"),
         ("base", "0xc846034039722c36e0d1cb9fad532f2648f331f654440c342eac241c238288fe"),
         ("arb", "0xbdc476e915d06bb289231e976f0bad115d0d53dfe655080e91a711fb68aaf932"),
         ("arb", "0x9a13eeee8a9e02a77dc69f9f9e7c774eea9df08178314b605868f3b68d33ac07")]
DRAIN = "0x471688e5fd9eba8fce53f3d012dc05d6213e5a7af0403ff6bb0a0fdc83d84487"


def upgrade(item):
    chain, h = item
    t, r = tx(chain, h), receipt(chain, h)
    d = t["input"].split("6a761202", 1)[1]  # execTransaction, possibly wrapped by a relayer
    off = int(d[9 * 64:10 * 64], 16) * 2
    n = int(d[off:off + 64], 16) * 2
    sig = d[off + 64:off + 64 + n]
    ok = [l for l in r["logs"] if l["topics"][0] == SUCCESS][0]
    digest = bytes.fromhex((ok["topics"][1] if len(ok["topics"]) > 1 else ok["data"])[2:66])
    signers = []
    for k in range(0, n, 130):
        q, v = sig[k:k + 130], int(sig[k + 128:k + 130], 16)
        if v in (27, 28):
            signers.append(ecrecover(chain, digest, v, q[:64], q[64:128]))
        elif v > 30:
            m = keccak(b"\x19Ethereum Signed Message:\n32" + digest)
            signers.append(ecrecover(chain, m, v - 4, q[:64], q[64:128]))
        else:  # v == 1: approved by the owner that sent the transaction
            signers.append("0x" + q[24:64])
    new = [addr(l["topics"][1]) for l in r["logs"] if l["topics"][0].startswith(UPGRADED)]
    b = int(t["blockNumber"], 16)
    return {"chain": chain, "tx": h, "time": block_time(chain, b), "sender": t["from"], "safe": t["to"],
            "new_implementation": new, "signers": signers,
            "owners_removed": [addr(l["topics"][1] if len(l["topics"]) > 1 else l["data"]) for l in r["logs"] if l["topics"][0] == REMOVED],
            "owners_added": [addr(l["topics"][1] if len(l["topics"]) > 1 else l["data"]) for l in r["logs"] if l["topics"][0] == ADDED]}


def received(t):
    """Transfers of one token to the receiver on Base, blocks 73047513-73053512 (about 20:21 to 23:41 UTC)."""
    total, txs = 0, set()
    for k in range(73047513, 73053513, 2000):
        for l in rpc("base", "eth_getLogs", [{"address": t, "fromBlock": hex(k), "toBlock": hex(k + 1999),
                                               "topics": [TRANSFER, None, "0x" + pad(RECEIVER)]}]):
            total += int(l["data"], 16)
            txs.add(l["transactionHash"])
    sym, dec = token("base", t)
    return {"token": sym, "address": t, "amount": total / 10 ** dec, "transactions": len(txs)}


pool = concurrent.futures.ThreadPoolExecutor(2)
window_job = pool.submit(pmap, received, ("0x4200000000000000000000000000000000000006", "0x833589fcd6edb6e08f4c7c32d4f71b54bda02913",
                                          "0xcbb7c0000ab88b473b1f5afd9ef808440eed33bf", "0x940181a94a35a4569e4529a3cdfb74e38fd98631"), 2)
rows = pmap(upgrade, UPGRADES, 4)
for r in rows:
    print(r["chain"], r["time"], r["sender"], "->", r["new_implementation"], "signers", r["signers"])
swaps = pmap(upgrade, SWAPS, 4)
for r in swaps:
    print("owner swap", r["chain"], r["time"], r["sender"], "removed", r["owners_removed"], "added", r["owners_added"], "signers", r["signers"])
safe = {}
for c in ("base", "arb", "eth"):
    o = words(call(c, SAFE, "0xa0e67e2b"))
    safe[c] = {"threshold": int(call(c, SAFE, "0xe75235b8"), 16), "owners": [addr(w) for w in o[2:2 + int(o[1], 16)]]}
    print(c, safe[c])
got = {}
for l in receipt("base", DRAIN)["logs"]:
    if l["topics"][0] == TRANSFER and len(l["topics"]) == 3 and addr(l["topics"][2]) == RECEIVER:
        got[l["address"]] = got.get(l["address"], 0) + int(l["data"], 16)
drain = {token("base", a)[0]: {"token": a, "amount": v / 10 ** token("base", a)[1]} for a, v in got.items()}
print("example drain", {k: v["amount"] for k, v in drain.items()})

window = window_job.result()
for x in window:
    print("received on Base", x)
save("evidence.json", {"received_on_base": window, "checked": utc(time.time()), "upgrades": rows, "owner_swaps": swaps, "safe_now": safe, "example_drain": {"tx": DRAIN, "received": drain}})
