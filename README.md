# Signal Station

I built Signal Station as a field notebook for Android and Pebble. Save the
readings you choose, compare places over time, and ask questions about what you
find. You can also chat from your wrist without collecting anything first.
The phone keeps full conversations and saved readings.

Install the separate **Signal Station** Android app alongside
your usual Pebble app. Signal Station owns chat, readings and local history;
the Pebble app keeps the watch connected. The watch app is still in testing.

## Source, releases, and previews

This repository contains the Pebble watch source. The separate
[Android companion](https://github.com/ambient-time/pebble-inspector-companion)
provides chat, readings, local history, and the standalone watch packaging.
The root package retains version **1.3.0** for the historical PKJS build;
standalone addon descriptors in the companion assign distribution versions.
Current source includes changes beyond the published package.

The [September 15 release record](docs/home-release-2026-09-15.md) records
**1.7.1** as the published
[Pebble Store release](https://apps.repebble.com/37360ca4d9764881bd1d6f4d).
The [October 3 preview record](docs/download-preview-2026-10-03.md) records
Pebble **1.8.1** and Android build **20** (`0.7.0-local-dev`) on the
[download page](https://dr.eamer.dev/downloads/apps/signal-station/), with
1.8.1 staged as a Store draft. These are dated observations, not a live check
of the Store or downloads.

Hold Down at home for [Home favorites](docs/watch-home.md) selected on the phone:
readings, declared controls and scenes from Home Assistant, openHAB or Geepers.
The phone owns credentials, exact-action permissions and dispatch. Home starts
unconnected, with no standing action grants. Existing short-button actions remain.

Private installation checkpoints and remaining device checks are recorded in
[the dated delivery history](docs/private-delivery-2026-10-03.md).
The [iOS/Garmin capability audit](https://github.com/ambient-time/pebble-inspector-companion/blob/codex/signal-consent/docs/signal-station/platform-capabilities.md)
describes future ports; it does not establish another working companion.

## Product direction

Signal Station is intended to combine conversation, speech, sensing and optional
home tools, including generic ESP32 integrations. Current replies are text-only:
Dick Tracy's phone speech, watch playback and Auto-read have not been ported.
The [direction and reuse guide](https://github.com/ambient-time/pebble-inspector-companion/blob/codex/signal-consent/docs/signal-station/product-direction.md)
separates existing capabilities, proposed reuse and the next validation gates.
Text, readings and Home favorites do not require a watch speaker.

## On your wrist

The 1.8.1 preview adds an exact review before each wrist question. After a
capture, Select asks about that specific saved record; after an answer, Select
starts a follow-up. The draft offers Review and send, per-question Home access,
Edit question, and Continue on phone. Home defaults to None for every new
question. The October 3 preview record documents these changes in 1.8.1; the
September release record documents 1.7.1 as published.

The home screen maps directly to the three right-hand buttons:

- **Up · Capture:** save the enabled readings on the phone without sending them
  to an answer provider. A provider key is not needed.
- **Select · Ask:** speak a question and read the provider's answer.
- **Down · History:** read the five most recent available saved records from the
  phone without a language model request.

Inside a report or history, Up/Down scroll. Back cancels active work and returns
home; Back at home exits. Hold Select at home for help. Phone settings manage
sources, providers, conversations, and saved history. Exiting the watch does not
clear saved records. The watch receives up to 900 UTF-8 bytes; open the phone for
complete records and older history.

Replies use a compact Markdown reading layout: distinct headings, indented
lists, quoted text and literal code blocks. Inline emphasis keeps its words
without the formatting markers; links show their labels. Open the full reply
on the phone for rich inline styling, tables and link destinations. The watch
does not open links or load images.

## Chat from your wrist

Ask a general question, then ask a follow-up in the same conversation. You do
not need to take a capture first. Signal Station uses the provider and model you
choose on the phone; provider usage charges apply. The phone keeps full replies
and recent conversation context, while the watch receives a short answer that
you can scroll. Dictation depends on the watch and Pebble host support.

For questions about saved readings, use **Ask** on the phone to choose
attachments, review the exact outgoing context and send. Readings, saved history
and confirmed memories are optional context for chat. Ordinary chat also works
without the watch. See the [user guide and downloads](https://dr.eamer.dev/downloads/apps/signal-station/).

The phone prepares capture receipts. The watch's short display allowance
is separate from the phone's saved-capture and chat-context budgets. A capture
limit warning refers to unsaved phone readings; a scan-retention warning refers
to additional radio results outside the bounded scan. The phone's History shows
source coverage.

## Phone setup

1. Open the [download page](https://dr.eamer.dev/downloads/apps/signal-station/)
   on your Android phone and tap **Download for Android**. Open the APK, allow
   installation from your browser if Android asks, then tap **Install**.
2. Open **Signal Station**. In **Ask → Set up answers**, choose a provider and
   model and add your own provider key. You can start a phone conversation now.
3. Keep your usual Pebble app installed and your watch paired there. Download
   the Pebble package from the same page and open it with that Pebble app.
4. In Signal Station, open **Settings → Connected devices → Watch connection**,
   choose your Pebble host and watch, then tap **Check connection**. Open Signal
   Station on the watch and press the middle right button to ask.

Provider keys stay in protected phone storage. Watch settings never open a web form for keys.
Stock recognition availability and app-specific OpenAI recognition are separate
from the answer provider. A provider or permission failure stays visible rather
than silently switching services.

Choose the sources to include before using Capture. The phone owns Bluetooth,
Wi-Fi, location, and phone-sensor collection. The watch can contribute battery,
a five-second motion summary, calibrated magnetic heading, and available health
measurements. The motion summary excludes samples affected by watch vibration.

Weather has separate switches for current conditions, a six-hour forecast,
daylight, air quality, and UV. Choose a city in the companion or use the phone's
approximate location. Weather requests send that place to Open-Meteo; sending
phone coordinates to the language model requires the separate Location switch.
Capture saves weather alongside the other readings. Every source starts off.

Health aggregates cover today and seven previous complete local calendar days:
steps, active seconds, distance, active/resting calories, sleep, and restful sleep.
Current activity and available heart rate are separate observations. Heart-rate
readings lack timestamps; the report says so. Missing measurements
are unavailable, never fabricated zeroes.

The last-sleep view uses the latest completed sleep episode lasting at least two
hours in the preceding 48 hours. This is an explicit main-sleep heuristic;
start/end times travel with it. It cannot establish sleep quality or a diagnosis.
Daily windows follow local midnights, including daylight-saving transitions.

## Compatibility and evidence

The watchapp retains UUID `e2fd86ec-dfb8-460c-afc1-ebe4d071657a` and builds for
Basalt, Chalk, Diorite, Emery, Flint, and Gabbro. Microphone and health availability
depend on the model, permissions, firmware, and companion. Round displays keep
their text within an inset reading area. The 1.7.1 addon retains the behavior introduced in 1.6.6: it keeps the backlight on while the app is visible and
restores automatic behavior when it loses focus or exits. It does not play speech.

[Signal Station validation](docs/signal-station-validation.md) records the
version 1.2.0 builds and protocol tests.
Physical pairing, recognition, survey delivery, permission behavior, and locked-
phone operation require a named-device run; building does not establish them.

## Build and check

With Node.js, Python 3, and a host C compiler installed, run the offline checks
from this repository:

```sh
npm run test:client
```

See [BUILD.md](BUILD.md) for the Pebble SDK build and standalone addon details.
The [parked speech experiment](docs/experiment-handoff.md) and
[reset investigation](docs/pebble-2-reset-investigation.md) retain historical
findings and their acceptance limits. The current text-only app does not use
the old server or establish speech playback support.

## Pebble Store release

The [Pebble Store listing](https://apps.repebble.com/37360ca4d9764881bd1d6f4d)
was recorded as public with version 1.7.1 on September 15, 2026. The watch app is
still in testing. Each of the six targets has a banner and three screenshots showing the home screen,
phone handoff and help. The
[download page](https://dr.eamer.dev/downloads/apps/signal-station/) provides
the separate preview channel described above. The
[Home release record](docs/home-release-2026-09-15.md) and
[1.7.1 publication receipt](store/publication-1.7.1.json) record that release's
package identity. The [earlier release receipt](store/publication-1.6.6.json)
records the 1.6.6 upload; the
[media update](store/assets/signals-20260914/publication.json) records the later
public listing and screenshot cleanup.

Hold Select while reading a reply, then tap Open full reply in the Android app. Android build 16 or later is required; the exact saved reply opens without replacing a phone draft. Resume conversation remains a separate action.

## Contribute

Start with [the build guide](BUILD.md). Keep changes small and describe the
behavior you tested. For watch changes, name the target and distinguish emulator
results from a physical-device run. Never include provider keys, personal
captures or identifiable radio scans in an issue or patch.

My original code and documentation use the [MIT License](LICENSE). Bundled
third-party software retains its own notices, including Pebble Clay.
See [public source access](docs/open-source.md) for repository and release details.

## Related

- [Signal Station companion](https://github.com/ambient-time/pebble-inspector-companion)
- [Signal Station download](https://dr.eamer.dev/downloads/apps/signal-station/)
- [F-Droid repository](https://dr.eamer.dev/downloads/fdroid/)
