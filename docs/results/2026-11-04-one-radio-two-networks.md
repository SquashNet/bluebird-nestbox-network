# Nov 4, 2026: can one radio use a WiFi network and run one at the same time?

**Question:** The Raspberry Pi Zero 2 W has one WiFi radio. Can it stay on a network and share it as a second network?

**Answer:** Yes. The radio can be a client and an access point at once, if both use the **same channel**.

## Setup

| Where | Pi | Network |
| --- | --- | --- |
| Not noted | camera14 | None needed. The command asks the WiFi driver what the radio can do |

## Results

| Check | Result |
| --- | --- |
| One client and one access point at once | **Allowed**, on one channel |
| Passing traffic from one network to the other | Possible. `nft`, the program for it, is installed |

## What it means

- **The relay needs no second WiFi adapter.**
- **The relay's network must use the channel of the network it shares.** `nestrelay start` takes care of that.
- **This is only what the driver promises.** The first real run was on [Nov 10](2026-11-10-relay-from-a-phone.md). camera11 gave the same answer on [Dec 16](2026-12-16-demo-setup.md).

<details>
<summary><b>Raw output</b></summary>

`nestrelay check` on camera14 (kernel 6.18.50+rpt-rpi-v7):

```text
Interface combinations this radio supports:
  #{ managed } <= 2, #{ P2P-device } <= 1, #{ P2P-client, P2P-GO } <= 1, total <= 3, #channels <= 2
  #{ managed } <= 1, #{ AP } <= 1, #{ P2P-client } <= 1, #{ P2P-device } <= 1, total <= 4, #channels <= 1
Yes: one combination allows a client (managed) and an AP at the same time.
'#channels <= 1' means both must use the same channel; nestrelay start does that.
```

The first combination allows two channels, but no access point (AP).

`command -v nft iptables` printed `/usr/sbin/nft`.

</details>
