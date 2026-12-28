# Changelog

## v1.5.2

- **No more frozen clock (ESP32-C2 board):** if a server went silent halfway
  through an answer, the clock could wait for it forever: the screen stopped
  and the settings page didn't open until the clock was unplugged. It now
  gives up after a few seconds and tries again later.
- **Restarts itself if it ever gets stuck (ESP32-C2 board):** if the clock
  makes no progress for 5 minutes, it restarts, and /api/status shows where
  it was stuck under `lastCrash`.

## v1.5.1

- **Safer settings page (both boards):** requests are checked more strictly
  before the password is asked for. A broken or hostile request from a
  device on your home network could restart the clock or stop its screen; it
  is now refused.
- **Smoother screen (ESP32-C2 board):** a browser that goes away halfway
  through a page no longer holds up the screen.
- **Update safety (ESP32-C2 board):** if a new version doesn't start and the
  clock goes back to the one before, the System tab says so with the right
  version, and automatic updates skip that version.
- **24-hour charts fill in again after a restart (ESP8266 board):** hours
  missed while the clock was off or offline are downloaded once it is back.
  In 1.5.0 the clock ran out of memory for that and the charts stayed short.
- **Settings survive a power cut** at the moment they are saved (both boards).
- **Recovery mode (both boards)** opens without the password only for devices
  on the clock's own setup network.
- **Safer installer (ESP32-C2 board):** its last step changes how the clock's
  flash is divided. If the clock can't write that, the installer now tries
  again or puts the old layout back, and doesn't restart until one of them is
  safely in place. Before, a failed write left a clock that needed a serial
  adapter to start again.

## v1.5.0

- **Price target:** a new setting on the Crypto tab. Type a price (for
  example 0.00000006) and the price flashes green when CAW rises to it, or
  red when it falls to it, for 5 minutes. The middle one of the shown chains'
  prices counts, so one chain a little off doesn't set it off. It flashes
  once each way, then waits until the price has moved 3% away from the target
  before it can flash again. Leave it empty to turn it off.
- **Sign-in for tools** (Digest, such as curl --digest): the same, stricter
  check on both boards. A recorded request can no longer be sent again: each
  sign-in code lasts 5 minutes and each request must count up. The signed
  address must be the page asked for. Basic sign-in, which sends the password
  itself, is refused. Wrong passwords count towards the same 1-minute lock as
  the sign-in page.
- **Release builds:** the build steps can only read the repository; only the
  step that attaches the files to the release can write, after checking them
  against SHA256SUMS.txt. The build actions are pinned to exact versions.
- **Big buy alert (ESP32-C2 board):** a buy of CAW worth at least the
  amount you set on the Crypto tab (0 turns it off) takes over the screen
  like a burn: the dollars, the chain, the CAW and an animated meme. Tick
  **Big sells too** for sells in red. The clock reads the trades of the main
  pool on each shown chain (Cronos, Base, Robinhood, BSC) from the public
  blockchain servers it already uses: Cronos about every 30 seconds, the
  others about every 90. Buys within a minute of each other add up. It stays
  silent during night mode unless you tick **During night mode too**. Preview
  it with **Preview the big buy alert**.
- **CRO staking alert (ESP32-C2 board):** when someone stakes at least the
  CRO you set on the Crypto tab (0 turns it off) with the crow with knife
  validator, the clock shows it like a big buy: the CRO staked and the
  validator's total. It reads the validator's stake from Crypto.org's public
  server about once a minute; stakes close together add up. Silent during
  night mode unless big buy alerts are on at night. Preview it with
  **Preview the staking alert**.
- **Price charts (ESP32-C2 board):** a new setting on the Crypto tab adds a
  7-day chart, a 30-day chart, or both, each on a screen of its own after the
  supply, wallet and LP screens: the first shown chain's price, its change
  over the period, and the high and low. In a synced group the leader's
  choice counts; an ESP8266 board in the group shows a chain in their place.
- **Clock sync:** an ESP32-C2 board now leads whenever one is in the group
  (before, the chip ID alone decided).
- **Clock sync:** a group with a clock still on 1.4 stays in step: the price
  chart screens join the shared rotation only once every clock in the group
  runs 1.5 or later. The Status tab shows how many clocks are older
  (`sync.olderClocks`). From 1.5, screens added in later versions stay in step
  too, with a chain shown in their place on boards without them.
- **ESP8266 board:** more free main-stack memory while the clock checks LP
  positions and wallet names.
- **Wallet tab:** a missing space between two sentences.

## v1.4.0

- **Sign-in page:** always sent whole. Depending on the page's length, the
  end of its script could be left off, and then every password was refused
  as wrong.
- **Polygon:** a backup server (dRPC) for the supply, wallet and name
  requests while Polygon's own server rests, like Cronos, BSC, Base and
  Arbitrum have. Its burns wait for the own server.
- **Wallet and LP screens:** a chain that can't be reached no longer keeps
  them off the screen. Its row shows "--" until it answers, and the total
  adds up the chains that did. /api/status lists such a chain under `wallet`
  as `missing`.
- **Prices:** one DexScreener request brings every chain's price instead of
  one request per chain (a chain it leaves out is asked for on its own).
  /api/status shows it as `dexscreenerAll`.
- **Clock sync:** a "Share this clock's wallets when it leads" choice on the
  Display tab. Untick it and the leading clock keeps its wallet addresses to
  itself; the other clocks show their own. /api/status shows it under `sync`.
- **Settings page:** a new Crypto tab holds the chains, time on each chain,
  price alert, burn alert and supply screen; the Display tab keeps the
  screen, clock sync, clock and time zone. With clock sync, the Crypto tab says
  when a clock leads the others, as it already did when one follows.
- **Automatic updates:** an "Install new versions automatically" choice on
  the System tab. A new release is installed at night, between 3 and 5 am,
  with the same download and SHA-256 check as the Install button. A version
  that fails three times, or that the clock had to go back from, waits for
  you. /api/status shows it under `updateCheck`.
- **New clocks (ESP32-C2):** the screen keeps its brightness while an update
  installs (it could drop to the night brightness until the update was done).

## v1.3.0

- **Backup servers:** when a chain's blockchain server is busy or down, the
  clock asks a second one on Cronos, BSC, Base and Arbitrum, so the burn
  totals, wallet and LP figures keep updating. Burn alerts on BSC, Base and
  Arbitrum wait for the chain's own server.
- **Busy servers:** a server that answers "too many requests" gets a rest
  for as long as it asks (1 to 30 minutes, or 10 if it doesn't say), and
  one that fails twice in a row rests for 10 minutes. Meanwhile the clock
  uses the backup, or leaves that chain until the rest is over. DexScreener
  and GeckoTerminal get the same rest after "too many requests": prices come
  from the other one meanwhile.
- **Several clocks:** each clock starts its chain checks at a random chain,
  so clocks that start up together don't all ask the same server at once.
- **ESP8266 board:** more free memory, and /api/status no longer needs a large
  block of memory to answer. Wallet and LP values under $10 show in full
  (they showed only "$").
- **Requests:** the clock names its version and the project's page in each
  request, so a data service can tell where the traffic comes from.
- **/api/status:** each burn chain says which server answered last
  (`server`: own, backup or none) and any rests, as do the price servers;
  block numbers are exact.

## v1.2.0

- **Sign-in page:** the settings page has its own sign-in page instead of
  the browser's password box, which some browsers and browser policies
  block. The password itself is never sent, the browser stays signed in
  until the clock restarts, and the System tab has **Sign out**. Tools such
  as curl still sign in as before.
- **Wi-Fi setup:** if the clock can't join after setup (a wrong Wi-Fi
  password, say), its setup network comes back after 1 minute instead of 2.
- **Display tab:** clock sync says up front that the leading clock shares
  its public wallet addresses with the other clocks on the Wi-Fi.
- **Wallet tab:** simpler wording for wallet names.
- **/api/status:** each LP chain says whether the wallets hold CAW in its
  pools (classic pools included), still without amounts.

## v1.1.0

- **Wallet names:** the wallet and LP screens take Unstoppable Domains names
  (".caw" and the others) as well as addresses: up to three on the Wallet
  tab. The clock looks up each name's 0x and Solana addresses on chain (Base,
  then Polygon), adds them to the ones typed in, and looks again once a day.
  The Wallet tab shows each name's addresses, the Status tab how the lookup
  is going, and the wallet and LP screens show the name.

## v1.0.0

- **LP screen** (Wallet tab, optional): the CAW your wallet addresses hold in
  liquidity pools, per chain, and the value of those positions, on a screen
  after the wallet screen. Classic pools on Cronos (VVS, MM Finance), Base
  (Uniswap, Aerodrome) and BSC (PancakeSwap), staked VVS pool tokens,
  concentrated (v3) positions on Cronos (Obsidian), Base (Uniswap, Aerodrome)
  and Robinhood (Uniswap), and Raydium on Solana. Show CAW and value, CAW
  only, or the value only.
- **Clock sync:** the LP screen rotates through the group when the leading
  clock shows it. Clocks still on 0.9.3 leave it out of their rotation, so
  update every clock in a group.

## v0.9.3

- **Old clock (ESP8266): more reliable updates.** "Check for updates" no
  longer stops with "Not enough memory to connect" when there is enough
  memory for the download.
- **Firmware box:** after an update on the old clock, how much memory the
  download had.

## v0.9.2

- **Old clock (ESP8266):** a smaller firmware, so there is more room on the
  board for later updates, and more working memory to spare while it fetches
  prices, burns and updates.
- **Clock sync:** the Display tab and README now say how the leading clock
  is chosen: automatically, by its chip ID (the Status tab says which clock
  leads).
- **Downloads:** a smaller source archive (the source only, without build
  files).

## v0.9.1

- **Burn alerts sooner:** each chain is checked about every 2 minutes (was
  about 6), and burn alerts can follow each other after 3 minutes (was 10).
  Burns in between are still added up and shown together.
- **Clock sync:** a following clock no longer replaces its own wallet
  addresses with the leading clock's when its settings are saved. After a
  burn alert, each clock goes straight back to its own screen. Sync ignores
  chains this firmware doesn't have, and stays off in safe mode.
- **Settings page:** a mistyped wallet address now refuses the whole form,
  before any other setting has changed. The Status tab reloads itself only
  during the first 15 minutes after a start.
- **Status page:** the daily update check's last result (`updateCheck`).

## v0.9.0

- **Wallet tracker** (new **Wallet** tab, optional): your CAW on every chain
  and its value, on a screen after the supply screen. Up to three 0x
  addresses (the same address on every EVM chain) and three Solana
  addresses, added up. Show CAW and its value, CAW only, or the value only.
- **Clock sync** (Display tab, optional): CAW Clocks on the same Wi-Fi rotate
  together and never show the same screen at once. With as many clocks as
  screens, each keeps its own screen and only the memes change. The clock
  with the lowest number leads; the others use its chains, time per chain,
  screens and wallet addresses, and their Display tab links to it.
- **Faster start:** the supply and wallet screens appear about a minute
  after the clock starts (was about six).
- **Status tab:** how far the supply and wallet screens are, and clock sync.
- A chain's holder count is shown only once all its sources are in (Solana's
  could show its first token's holders alone for a few minutes).

## v0.8.0

- **Update notices:** the clock checks for a new version once a day. When one
  is out, a small green dot appears next to the Wi-Fi icon and the settings
  page says which version is available. Install it from the **System** tab
  as before; nothing is installed without you.
- **ESP32-C2 board (SDC2):** faster price updates. The clock reuses its secure
  connection to each price and burn source instead of starting a new one each
  time (about 35 ms instead of 1.3 s per connection).
- **ESP32-C2 board (SDC2):** a new built-in animated meme, CAW-verse.

## v0.7.1

- **Check for updates → Install works again on the ESP8266 board (SDP).**
  Installing from GitHub stopped with "Not enough memory to connect to
  release-assets.githubusercontent.com" on 0.7.0. Update mode now leaves more
  memory free for the download. Clocks on 0.7.0 with the ESP8266 board need
  this version installed once by hand (System → Install a file with
  `caw-clock-0.7.1.bin`); later updates work from the settings page.
- Clocks on a test version (such as `0.7.0-rc2`) now see the release of the
  same number as newer.

## v0.7.0

- **New model: the SD PRO with an ESP32-C2 board ("SDC2").** Newer SD PRO
  clocks have an ESP32-C2 instead of the ESP8266. CAW Clock now runs on them
  with the same screens, settings page, memes, alerts and updates. Install it
  from the clock's factory update page with
  `SDC2-CAW-Clock-Installer-<version>.bin`: the installer joins the Wi-Fi the
  clock already uses, downloads CAW Clock from this release, checks it and
  starts it ([INSTALL.md](INSTALL.md#4-install-on-the-sd-pro-with-an-esp32-c2-board-sdc2)).
- **Direct burns on Cronos:** CAW sent straight to the dead wallet now gets a
  burn alert too: the amount, who burned it and the total burned. The Great
  Furnace's burns have their own picture. Bridge burns show as before.
  The Status tab's last burns link each burn's transaction on the chain's
  explorer.
- **Install a file** (System tab) checks that a firmware file is for this
  clock's board before installing anything, and refuses the other board's
  file ("This file is not firmware for this clock"). Check for updates checks
  the same.
- **One-file install from the stock firmware** on the ESP8266 board too:
  `SDP-CAW-Clock-Installer-<version>.bin` through the clock's own update page
  sets up Wi-Fi, the clock password and the time zone, then downloads, checks
  and installs CAW Clock (no Mini Display step).
- Prices always show four digits after the zero count (`$0.0₈4370`, was
  `$0.0₈437` when a source sent fewer), so every chain's price has the same
  width.

## v0.6.0

- **Supply screen** (Display tab): where CAW is, like the
  CAW site's supply panel: a ring of each chain's share, the circulating
  supply, total burned, holders, and a row per chain with its share and
  holders. Shown once each round of chains.
- **BSC** as a fifth price chain (PancakeSwap CAW/WBNB): choose it under
  Chains on the Display tab.
- New clocks show a new meme with each chain (it was every minute). Clocks
  already set up keep their choice (Memes tab).
- A chain with no trades in the last hour shows its 1H change as +0.0%
  instead of "N/A".
- Burn alert: the route shows each chain's logo ("[logo] bsc to [logo]
  solana"), now for BSC, Polygon and Arbitrum too.
- **Recovery mode** for a forgotten clock password: plug the clock in 3 times
  in a row, each time for under 10 seconds. It opens its setup network for
  15 minutes with the key on screen, where a new password can be set.
  Settings and memes are kept.
- Check for updates → Install: more memory for the download, and when
  memory is too broken up the clock says so and tries again instead of
  restarting. An update tried before a new release's files are attached says
  to try again in a few minutes.
- About 4 KB more free memory during every price, burn and holder check:
  the clock loads only the certificates its servers use (the two larger
  ones only if a server ever needs them). After long running times this
  keeps clear of the memory limit at which a check is skipped.
- Security: a clock without a password answers only at its own address or
  network name, so a malicious website can't reach its settings through a
  domain pointed at the clock (DNS rebinding). Clocks with a password were
  not affected.

## v0.5.0

- **Burn alert:** when someone bridges CAW, the 0.5% the bridge burns takes
  over the screen for 20 seconds: the amount burned, the route (e.g. "bsc to
  solana"), the amount bridged and the total burned, counted the same way as
  the CAW Discord's burn bot. The clock reads the bridge's contracts on
  Cronos, BSC, Base, Polygon, Arbitrum and Robinhood every few minutes;
  bridges from Solana count too (their burn happens when they arrive). At
  most one alert every 10 minutes; burns in between are added up ("3
  bridges").
  - Display tab: **Burn alert** on/off (on by default) and **Preview the burn
    alert**.
  - Status tab: **Burns**: total burned, the last burns, each chain's last
    check.
  - `/api/status`: `burns`.
- Memes tab: **Show all** and **Hide all** for the built-in and uploaded memes
  (to keep just one: Hide all, then Show that one).
- Setup screen: the Wi-Fi problem ("check the Wi-Fi password") fits on the
  screen.
- Pages shown just before a restart (Wi-Fi saved during setup, factory reset,
  update installed) now arrive complete.
- Installer for clocks on the factory firmware: status messages use a second
  line when needed instead of being cut off.

## v0.4.0

- Update from the settings page: **System → Check for updates**, then
  **Install**. Downloads are checked against the release's SHA-256 before they
  are installed. The clock checks only when you press the button.
- Built-in backup during updates: the clock keeps a copy of the current
  version while an update installs and returns to it automatically if the new
  version doesn't start correctly.
- Price alert: when a chain moves more than a set amount in an hour (default
  10%; Display tab), the clock shows that chain and the price flashes green
  or red for 5 minutes.
- 12- or 24-hour clock (Display tab).
- Smoother, more efficient performance: more free memory, a firmware about
  40 KB smaller (quicker updates) and lighter settings pages; cleaner progress
  display while updating.
- Dependable over long running times; a chain on the backup price source
  returns to DexScreener by itself; room for longer custom time zones.
- Setup network key made with the Wi-Fi radio on, for full randomness.
- `/api/status`: `freeContStackBoot`, `stackLowWork`, `rollbackCopy`, per-chain
  `alert`, `not_listed` when DexScreener doesn't list a pool; `tlsStackMax`
  now reports the TLS stack's real peak.

## v0.3.0

- Settings page in tabs (Status, Display, Memes, System); the meme library is
  inside the Memes tab. "Picture" is now "meme" in the page; royal purple
  replaces yellow.
- Fixed random restarts (and a restart loop into safe mode): the price fetch
  used too much of the main stack, which Wi-Fi interrupts share.
- Steadier price fetches: TLS sessions are reused, so most fetches skip the
  full handshake; crash reports now also cover watchdog resets and name the
  firmware build; `connectMs`, `resumed` per chain and `freeContStack` in `/api/status`.
- Night mode: dim or switch off the screen between two times of day.
- Settings requests from other websites are refused (cross-site protection);
  stronger setup-network key; warning when no clock password is set.
- Offline: failed price fetches back off and no longer freeze the settings
  page; chains refresh spread out instead of all at once.
- Failed firmware uploads restore time sync; partial settings requests can't
  blank the screen; fewer flash writes.
- Larger 56 px top-left picture with a meme library: built-in memes in the
  firmware plus memes uploaded from the settings page (Memes tab:
  add, hide/show, delete; resized in your browser; kept across firmware
  updates; up to 200), rotating on a timer or with each chain.
- Animated memes: upload a GIF on the Memes tab (up to 30 frames, resized in
  your browser) and it plays in the picture slot.
- 16 CAW memes built in, two of them animated (hide any you don't want from the same page).
- `lightSensorRaw`, `nightMode`, `passwordSet`, `primaryResult`, `memes` in
  `/api/status`.

## v0.2.0

CAW-only firmware: the clock fetches prices itself. The Home Assistant
dashboard engine from v0.1.0 is gone; that is what freed the memory the
HTTPS price fetch needs (v0.1.0 showed "--" for this reason).

- Fixed CAW screen drawn directly: subscript price, 1H / 24H, 24-hour chart,
  liquidity / volume / market cap, ticker; red on down days, grey when stale.
- Price data from DexScreener (4 KB TLS buffers), GeckoTerminal as backup,
  certificate-validated HTTPS.
- Chains: Cronos, Solana, Base and Robinhood with their logos, rotating; chains
  and time per chain set in the settings page.
- 24-hour chart filled in from GeckoTerminal hourly history at start-up,
  gaps (hours without trades) carried forward; kept across restarts.
- First-time setup: WPA2 setup network with the key on screen, Wi-Fi network
  list, clear join errors, settings address shown after connecting.
- Settings page with Digest sign-in: markets, brightness, chains, picture
  rotation (ready for bundled memes), 63 time zones, Wi-Fi, password,
  firmware install, restart, factory reset; `/api/status` JSON.
- Default time zone UTC; the setup page preselects the phone's zone.
- Safety: price fetches skipped when memory is short (no crash), safe mode
  after three quick restarts, last restart reason in the status.
- Interrupted firmware uploads are discarded and the screen recovers.

Upgrading from v0.1.0: Wi-Fi and the clock password are kept; set the time
zone again on the settings page.

## v0.1.0 (pre-release)

CAW screen inside the Home Assistant Mini Display firmware with a CAW / Home
Assistant mode selector. Fit the 1,044,464-byte OTA limit; on the device the
price fetch ran out of memory.
