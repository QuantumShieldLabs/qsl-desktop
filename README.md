# QSL Desktop

**The desktop prototype for QSL's post-quantum messaging research.**

A Tauri application with a Rust client core linked in-process. The [dependency manifest](src-tauri/Cargo.toml) pins the [core revision used by this prototype](https://github.com/QuantumShieldLabs/qsl-protocol/tree/f472a072344fc59597fd9ff75d74277c2a367600). The current public prototype explores local vaults, identity, relay configuration, invitations and contacts.

> [!WARNING]
> Pre-release, not independently audited and not production-ready. The current public application does not provide message sending or receiving. Do not use it for safety-critical communications.

## The experience we’re working toward

[![QuantumShield Chat v7 with a sample conversation and simulated delivery marks.](https://quantumshieldlabs.org/images/desktop-v7/msg-01-conversation.webp)](https://quantumshieldlabs.org/preview/msg-01/)

*Approved v7 design preview. The sample conversation, identity checks and network state are simulated. The layout, controls and steps will change as the app develops.*

In the [setup preview](https://quantumshieldlabs.org/preview/set-02/), confirm a generated five-word passphrase to open empty Chats offline in the same window. Identity and Recovery are separate Settings pages. The design requires a verified identity backup before the first invitation or message. The demo omits that prompt.

QSL aims to minimize what an adversary can learn about a conversation. In the planned **Katzenpost/Pigeonhole (KP)** transport, the Katzenpost mixnet would carry traffic and Pigeonhole would store encrypted messages for recipients to retrieve. The integrated two-client exchange and its privacy evaluation remain ahead.

**What would the check mark tell you?** In the intended design a storage confirmation means the network accepted an encrypted message. A later authenticated receipt tells the sender that the recipient's device processed it. A person may open the conversation later. [Read the delivery-receipt note](https://quantumshieldlabs.org/technology/delivery-receipts/).

[Review all 93 v7 screens on GitHub](docs/interface-study/v7/README.md) · [Explore the synthetic interface preview](https://quantumshieldlabs.org/preview/) · [See the current development status](https://quantumshieldlabs.org/progress/) · [Give feedback on a delivery mark](https://github.com/orgs/QuantumShieldLabs/discussions/60#user-content-msg-02)

## Current capabilities

| Area | Public prototype |
|---|---|
| Local lifecycle | Vault creation, identity display, unlock and security settings |
| Relay setup | Relay address, access token, CA configuration and connection reporting |
| Contact setup | Create, redeem and revoke invitations; record and manage contacts |
| Messaging | Sending and receiving are not available |
| Distribution | No supported release package or update channel is established by this README |

Feature descriptions are separate from security qualification. Interfaces and stored development data can change between revisions; use disposable test data.

## Architecture

```mermaid
flowchart LR
    UI[HTML, CSS and JavaScript] --> Shell[Tauri shell]
    Shell --> Core[Revision-pinned qsc Rust library]
    Core --> Vault[Local encrypted vault]
    Core --> Relay[Configured relay]
```

The frontend uses vanilla web assets. The Rust dependency graph, system webview and operating system remain part of the supply chain and security boundary. A small frontend is an aid to review, not evidence of supply-chain immunity.

Configure the connection in the Settings › Relay pane. Contact aliases are local data. While unlocked, the app checks in the background for invitation completion; network activity is not limited to explicit button presses. The relay can observe traffic metadata. Future transport or message-flow designs are not implemented features merely because they appear in project plans.

## Build for development

Use the repository's [Rust toolchain pin](rust-toolchain.toml), the Tauri v2 CLI and the system dependencies for your Linux distribution. The [CI workflow](.github/workflows/ci.yml) records the build/test environment used by this repository.

The existing development launch path is:

```bash
git clone https://github.com/QuantumShieldLabs/qsl-desktop
cd qsl-desktop
cargo tauri dev
```

There is no npm installation step. Network experiments require a test relay; see [qsl-server](https://github.com/QuantumShieldLabs/qsl-server). The current public target is Linux. Other platform or packaging work is not a supported-release claim.

## Review and contribute

Start with [CONTRIBUTING.md](CONTRIBUTING.md). Useful reports include the application revision, operating system, exact interaction and observed result. Use synthetic data and remove sensitive information from screenshots and logs.

For protocol specifications and cryptographic evidence, see [qsl-protocol](https://github.com/QuantumShieldLabs/qsl-protocol). Report security-sensitive findings privately through [SECURITY.md](SECURITY.md).

## Related components and license

[Protocol and core](https://github.com/QuantumShieldLabs/qsl-protocol) · [Relay](https://github.com/QuantumShieldLabs/qsl-server) · [Encrypted-object service](https://github.com/QuantumShieldLabs/qsl-attachments)

`AGPL-3.0-only`. See [LICENSE](LICENSE).
