# CAW Clock

Firmware that turns a **JUZIPi SD PRO** desk clock into a live **CAW (crow
with knife)** display. Both boards are supported: the ESP8266 (ESP-12F) and
the ESP32-C2 of newer clocks (4 MB flash, 240 × 240 screen). It runs on its
own: no server, app or account.

![CAW Clock on its four chains: Cronos, Solana, Base and Robinhood](docs/caw-screens.png)

![BSC, the supply screen and the wallet screen (made-up holdings)](docs/caw-screens-new.png)

![Burn alerts: a bridge burn, another wallet's burn and The Great Furnace's](docs/burn-screens.png)

![ESP32-C2 board: a big buy alert, a CRO staking alert and the 7-day chart (example figures)](docs/alerts-charts.png)

## What it shows

It rotates through the main CAW pool on **Cronos, Solana, Base, Robinhood and
BSC** (you choose the chains and the time on each), with:

- the CAW price with a subscript zero count (`$0.0₈4785`), 1H and 24H change,
  and a 24-hour chart, filled in from history right after the first start
- liquidity, 24H volume and market cap (always the overall CAW figure)
- green or red by the 24-hour move; the ticker ring turns grey when the data
  is stale
- the time (your time zone, 12- or 24-hour) and Wi-Fi state, with a small
  green dot when a new version is out
- CAW memes in the corner: the built-in ones (the ESP32-C2 board also has the
  animated CAW-verse) and your own uploads, still or animated

And between the chains:

- **Price alert:** when a chain moves a lot in an hour, the clock jumps to it
  and the price flashes green (up) or red (down) for 5 minutes
  ([picture](docs/price-alert.png)).
- **Price target:** set a price on the Crypto tab, and the price flashes the
  same way when CAW rises or falls to it (the middle one of the shown chains'
  prices counts). Once each way, until the price has moved 3% away again.
- **Burn alert:** when someone bridges CAW, the 0.5% the bridge burns takes
  over the screen for 20 seconds: the route with each chain's logo ("bsc to
  solana"), the amount bridged and the total burned
  ([picture](docs/burn-alert.png)). CAW sent straight to the Cronos dead
  wallet gets an alert too, with who burned it; The Great Furnace's burns
  have their own picture. The Status tab links each burn's transaction.
- **Supply screen:** where CAW is, each chain's share in a ring, the
  circulating supply, total burned and holders
  ([picture](docs/supply-screen.png)).
- **Wallet screen** (optional): your CAW on every chain and its value, for up
  to three 0x and three Solana addresses; CAW and its value, CAW only, or the
  value only ([picture](docs/wallet-screen.png), made-up holdings). A chain
  that can't be reached shows "--" until it answers. Names
  from Unstoppable Domains (".caw" and the others) work too: the clock looks
  up their addresses.
- **LP screen** (optional): the CAW the same addresses hold in liquidity
  pools, per chain, and the value of those positions (both tokens): classic
  pools and concentrated (v3) positions, staked VVS pool tokens included
  ([picture](docs/lp-screen.png), made-up holdings).
- **Big buy alert** (ESP32-C2 board): when someone buys CAW worth at least
  the amount you choose (0 for off) at once, the clock shows it full
  screen: the dollars, the chain and the CAW, with an animated meme. Big
  sells too, in red, if you tick the box. It watches the main pool on each
  shown chain (Cronos, Base, Robinhood, BSC; not Solana) from the same public
  blockchain servers as the burns: Cronos about every 30 seconds, the others
  about every 90. Buys close together add up ("3 buys"). Silent during night
  mode unless you tick **During night mode too**.
- **CRO staking alert** (ESP32-C2 board): when someone stakes at least the CRO
  you choose (0 for off) with the crow with knife validator on the Cronos POS
  chain, the clock shows it full screen: the CRO, and the
  validator's total stake. It reads the validator's stake about once a minute
  from Crypto.org's public server. Silent during night mode unless big buy
  alerts are on at night.
- **Price charts** (optional, ESP32-C2 board): the price over 7 days or
  30 days, or both, each on a screen of its own with the change, high and
  low, after the supply, wallet and LP screens. They chart the first shown
  chain.

### Several clocks

With **Clock sync** on, CAW Clocks on the same Wi-Fi rotate together and
never show the same screen at once. With as many clocks as screens, each keeps
its own screen and only the memes change. One clock leads, chosen
automatically: an ESP32-C2 board if there is one, then by chip ID (a number
built into each clock; the Status tab says whether a clock leads or follows). The others use its chains, time per
chain, screens and wallet addresses, and their Crypto tab links to it.

Use clock sync on your own Wi-Fi. The leading clock shares its public wallet
addresses with every clock on the same Wi-Fi that has sync on, and those
clocks show its wallets. On shared Wi-Fi (an office, a share house), that
includes other people's clocks. To keep its addresses to itself, untick
**Share this clock's wallets when it leads** (Display tab) on the leading
clock; the other clocks then show their own wallets.

### Where the figures come from

- **Prices:** DexScreener, with GeckoTerminal as a backup and for the chart
  history.
- **Burns and supply:** straight from the blockchains. The clock asks public
  blockchain servers (RPC) on Cronos, BSC, Base, Polygon, Arbitrum,
  Robinhood and Solana for the bridge's burn events, CAW sent to the Cronos
  dead wallet and each chain's supply. The total burned is counted the way
  the CAW Discord's burn bot counts it. Cronos, BSC, Base, Polygon and
  Arbitrum have a second server for when the first is busy or down.
- **Holders:** GeckoTerminal (Solana counts both CAW tokens, as the CAW site
  does).
- **Wallet:** the same blockchain servers (each EVM chain's token balance,
  both CAW tokens on Solana), valued at the Cronos price like the market cap.
  Wallet names: Unstoppable Domains' name registry on Base, then Polygon,
  through the same servers (no account or key).
- **LP:** the same blockchain servers. Cronos: VVS, MM Finance, Obsidian;
  Base: Uniswap, Aerodrome; BSC: PancakeSwap; Robinhood: Uniswap; Solana:
  Raydium. A pool's CAW is your share of it; a concentrated position's comes
  from its range and the pool's price, fees it is owed included. The other
  token is valued at the pool's own price when it is USDC, USDT, USDG, WETH,
  WCRO or WBNB (in other pools only the CAW counts). Each chain is checked
  about every 15 minutes.

## Install

**Step-by-step guide for every route, setup and troubleshooting:
[INSTALL.md](INSTALL.md).** In short, download the file for your board from
the [latest release](https://github.com/caw7777/caw-clock/releases/latest)
(and check it against `SHA256SUMS.txt` if you like):

| Clock is running | How to install |
|---|---|
| Its original (stock) firmware, **ESP32-C2 board** | Factory web page → **Firmware Update (OTA)** → `SDC2-CAW-Clock-Installer-<version>.bin`. It joins the clock's Wi-Fi, downloads and checks CAW Clock, and starts it ([details](INSTALL.md#d-from-the-factory-firmware-sdc2)). |
| Its original (stock) firmware, **ESP8266 board** | Its web page → firmware update → `SDP-CAW-Clock-Installer-<version>.bin`. It opens a setup network for your Wi-Fi, clock password and time zone, then downloads, checks and installs CAW Clock ([details](INSTALL.md#c-from-the-factory-firmware)). |
| CAW Clock | Nothing to download: settings page → **System** → **Check for updates** → **Install**. Or **Install a file** with `caw-clock-<version>.bin` (ESP8266) or `caw-clock-sdc2-<version>.bin` (ESP32-C2). |

Not sure which board? The factory update page takes files starting with `SDP`
(ESP8266) or `SDC2` (ESP32-C2). Don't rename the files, and don't unplug the
clock while it restarts after an install. Other routes are in
[INSTALL.md](INSTALL.md).

## First-time setup

1. The clock shows **Set up CAW Clock** with a network name
   (`CAW-Clock-XXXXXX`) and a key.
2. Join that network with the key. Your phone may say "no internet": stay
   connected. Open `http://192.168.4.1`.
3. Pick your Wi-Fi from the list (2.4 GHz only), enter its password, choose a
   clock password (8–32 characters) and check the time zone (preselected from
   your phone).
4. The clock joins your Wi-Fi and shows **Connected** and its settings-page
   address for 10 seconds. Sign in there with the clock password.

If it can't join, it says why ("network not found", "check the Wi-Fi
password") and reopens the setup network after a minute.

**ESP32-C2 board after its installer:** the clock joins the Wi-Fi it already
used and shows its settings-page address, without a setup network. Open it
and straight away set a clock password (**System** tab) and your time zone
(**Display** tab; until then the clock shows UTC).

Forgot the clock password? Plug the clock in 3 times in a row, each time for
under 10 seconds: it opens its setup network for 15 minutes so you can set a
new one. Settings and memes are kept ([details](INSTALL.md#troubleshooting)).

## Settings page

`http://<clock address>/`, signed in with the clock password. Six tabs:

![The settings page's six tabs (made-up data)](docs/settings-tabs.png)

- **Status:** each chain's price and last update; total burned, the last
  burns (each with a link to its transaction) and each chain's last check;
  after a start, how far the supply, wallet and LP screens are; clock sync; the
  clock's address, signal and memory
- **Display:** brightness, night mode, clock sync (and whether a leading
  clock shares its wallets), 12- or 24-hour clock, time zone
- **Crypto:** chains and the time on each, price alert, price target, burn
  alert (with **Preview the burn alert**), big buy alert (ESP32-C2 board, with
  **Preview the big buy alert**), CRO staking alert (ESP32-C2 board, with
  **Preview the staking alert**), supply screen, price charts (ESP32-C2 board)
- **Memes:** rotation, and the meme library (add, hide, delete, show all /
  hide all)
- **Wallet:** your 0x and Solana addresses (one per line, up to three of
  each; leave them empty to turn it off), up to three names (name.caw), what
  the wallet screen shows, and
  the LP screen (off, or what it shows)
- **System:** Wi-Fi, clock password, sign out, check for updates, install
  new versions automatically, install a file, restart, factory reset

`http://<clock address>/api/status` has everything as JSON, including memory
and the last restart reason, but never wallet addresses or amounts.

**Giving the clock away?** Use **Factory reset** (System tab): it erases the
Wi-Fi details, password, settings, wallet addresses and uploaded memes, and
the clock starts in setup mode.

## Safety and security

- **No phone home:** the clock has no account, no analytics and no server of
  ours. Nobody can see how many clocks there are or what they show. It only
  connects to:
  - the price sites (DexScreener, GeckoTerminal) and public blockchain
    servers, for the figures it shows;
  - GitHub, once a day, to see whether there's a new version (it only reads
    the latest version number), and to download one when you install it;
  - the time servers pool.ntp.org and time.google.com, for the clock.

  Each request names the app and its version ("CAW-Clock/1.5.0"), nothing
  else about the clock. Your wallet addresses only go to the blockchain
  servers that look up their balances; no one else gets them.
  Clock sync stays on your Wi-Fi.
- **Internet data** (prices, burns, wallets, updates): HTTPS with certificate
  checks against built-in roots (GTS, ISRG, SSL.com, USERTrust).
- **Settings page:** HTTP on your network. Its sign-in page never sends the
  password: it sends a one-time code scrambled with it (SHA-256), and the
  browser then stays signed in until the clock restarts or you sign out. Five
  wrong passwords lock sign-in for a minute. Tools such as curl can sign in
  with Digest (user **admin**). The page content isn't encrypted. Without a
  clock password it answers only at the clock's own address or network name, so a
  website can't reach it through a domain pointed at the clock (DNS
  rebinding). Set a password anyway.
- **Firmware uploads** need the clock password (or the setup network, whose
  key is only shown on the clock's screen). Every file is checked to be for
  this clock's board before anything is installed. Images are not signed.
- **Updates** come from this repository's releases and are installed only if
  their SHA-256 matches the release's `SHA256SUMS.txt`. The clock checks once
  a day (or when you press **Check for updates**) and installs only when you
  press **Install**, or, with **Install new versions automatically** ticked
  (System tab), at night between 3 and 5 am, with the same SHA-256 check.
- **Built-in backup:** the ESP8266 board keeps a copy of the current version
  while an update installs (about 1 MB of meme storage, freed again after 10
  minutes) and goes back to it if the new version doesn't start. The ESP32-C2
  board keeps the previous version in its second program slot and goes back
  to it if a new version keeps crashing when it starts.
- **Recovery mode:** three quick power-ons (each under 10 seconds) open the
  setup network for 15 minutes to set a new clock password, with the key shown
  only on the clock's screen. Nothing is erased.
- **Safe mode:** after three quick restarts in a row the clock stops fetching
  prices and keeps the settings page and firmware upload working.
- **Wallet addresses and names** stay on the clock; a name is looked up on
  the blockchain servers above. With clock sync on, the clocks
  announce themselves on your Wi-Fi every 10 seconds (UDP broadcast, port
  41777), and the leading clock sends its wallet addresses to the others the
  same way, not encrypted.

### What it doesn't protect against

- **Someone watching your Wi-Fi.** The settings page is for your own network.
  Anyone who can see its traffic (an open or shared Wi-Fi, or a compromised
  device on it) can copy a signed-in browser's cookie and change the
  settings, or record a sign-in and try passwords against it offline. Use the
  clock on a network you trust, give it a password you don't use anywhere
  else, and don't open its port to the internet. The clock holds no keys or
  funds, only public wallet addresses.
- **What a tool sends.** Digest sign-in (curl and the like) proves the
  password without sending it, and a recorded request can't be sent again,
  but the request itself (the settings in a form, say) isn't signed: on a
  watched network it could be changed on the way.
- **A tampered release.** Updates are checked against `SHA256SUMS.txt` from
  the same release. That catches a damaged or swapped download, but not a
  release that was changed at the source (through the GitHub account, say):
  updates aren't signed with a separate key. If that matters to you, leave
  automatic updates off and install versions you've looked at.

## Building

The firmware source is in `caw-working-source.zip` (PlatformIO 6.1.19,
`espressif8266@4.2.1`, Python 3.12):

```sh
unzip caw-working-source.zip -d build && cd build/caw-working
pip install "platformio==6.1.19"
(cd firmware && pio pkg install -e sdpro_caw_standalone)
make test-native                      # native unit tests
cd firmware && pio run -e sdpro_caw_standalone
```

The image is `firmware/.pio/build/sdpro_caw_standalone/firmware.bin`; it must
stay under the 1,044,464-byte OTA slot.

**ESP32-C2 board:** `caw-c2/` builds the same app from the same sources on
ESP-IDF 5.5 ([pioarduino](https://github.com/pioarduino/platform-espressif32),
which needs the PlatformIO Core the release workflow pins), after the ESP8266
build above (it reuses that build's ArduinoJson):

```sh
pip install "platformio @ https://github.com/platformio/platformio-core/archive/d8c21353ee2eccae6ecb5a3a95f8e75612e8887a.zip"
cd caw-c2 && pio run                  # caw-c2/.pio/build/sdc2/firmware.bin, at most 1,572,864 bytes
export CAW_INSTALLER_VERSION=<version> CAW_INSTALLER_SHA256=<sha256 of caw-clock-sdc2-<version>.bin>
cd installer && pio run               # the installer, at most 786,432 bytes
```

Asset scripts (run by hand, outputs committed): `caw_chain_icons.py` (chain
logos), `caw_memes.py` (built-in memes: `assets/memes`, plus
`assets/memes-sdc2` for the ESP32-C2 board only), `caw_furnace.py` (The Great
Furnace's burn picture), `caw_timezones.py` (time zones from the IANA
database).

### CI

| Workflow | Runs | Does |
|---|---|---|
| Build CAW standalone | changes to the source zip | the ESP8266 firmware and the native tests |
| Release CAW Clock firmware | a release is published (or a manual dry run) | both boards' firmware and installers, attached to the release |

### Release files

| File | What |
|---|---|
| `caw-clock-<version>.bin` | the firmware (ESP8266 board) |
| `caw-clock-sdc2-<version>.bin` | the firmware (ESP32-C2 board) |
| `SDP-CAW-Clock-Installer-<version>.bin` | installer for ESP8266 clocks on their stock firmware |
| `SDC2-CAW-Clock-Installer-<version>.bin` | installer for ESP32-C2 clocks on their factory firmware |
| `SHA256SUMS.txt` | checksums of all files |
| `caw-clock-<version>-source.tar.gz` | the source used for the build |
| `caw-clock-<version>-relink.tar.gz` | the ESP8266 core, SDK and libraries as built, plus compiled objects, for rebuilding with a modified core (LGPL); see `RELINKING.md` inside |
| `LICENSE`, `THIRD_PARTY.md` | licences and third-party notices |

Changes: [CHANGELOG.md](CHANGELOG.md).

## Licence

MIT, see [LICENSE](LICENSE). Based on
[Home Assistant Mini Display](https://github.com/piotrkochan/homeassistant-minidisplay)
by Piotr Kochan (MIT). Third-party components keep their own licences, listed
in `THIRD_PARTY.md` (in the source zip and attached to every release). Chain
logos are trademarks of their owners and only identify which chain is shown.
The built-in memes are community images and are not covered by the MIT
licence.
