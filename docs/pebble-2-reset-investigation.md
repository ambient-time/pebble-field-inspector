# Pebble 2 reset investigation

Historical investigation record, September 9, 2026. Holds and download-page
status below describe that date; see [later release evidence](home-release-2026-09-15.md).

Watch installation is paused following an owner report of a hard reset after
sideloading. The owner subsequently confirmed erased settings and return to setup, and
reported needing to delete the app to restore the watch. The owner believes
the deleted app was the Android companion; retain that uncertainty. The exact
sideload/launch/capture trigger remains unconfirmed. Do not treat the correction below as proof of the reported reset's
cause, and do not ask the owner to repeat the installation to test it.

The public download page and index carry a settings-wipe warning. Android and
watch install buttons and setup instructions were removed from the page; the
earlier phone-only recommendation is withdrawn. Existing artifact URLs and
catalog records remain available; this is not a server-wide binary quarantine.
The publication staging tool now refuses to stage Signal Station while the page
is marked paused. Android lab 8 still contains watchapp 1.3.0. No
replacement PBW or APK was published during this investigation.

## Reproduced failure

The released PBW is SHA-256
`3809a2c03cebbd5115d4607b4fcfd74d8a84e335d96ac37660b48a517f4dc70b`.
It starts in the SDK 4.33.1 Diorite emulator. Sending a native capture request
with no enabled watch sources caused the app to disappear. The next screenshot
request timed out fetching WatchVersion; a direct emulator monitor screenshot
showed the system watchface. No settings wipe was established.

The generated keys are 10001 (RequestId), 10018 (Command), and 10019 (Enabled).
Using the manifest array indexes without their generated 10000 offset does not
exercise capture and is not a valid reproduction.

```sh
pebble send-app-message --emulator diorite --uint 10001=80003 \
  --string '10018=capture' '10019=[]'
```

The actual Diorite binary calls `next_snapshot` recursively at each empty batch.
Its stack frame uses 232 bytes before called helpers, and the all-disabled path
visits 20 batches. This is a concrete stack-growth defect. The install/launch path
does not itself collect sensors, so a capture failure does not explain an
installation-only reset without further evidence.

## Correction and checks

Empty batches now advance in a loop. Nonempty batches still wait for their
outbox acknowledgement; the final empty completion packet is retained. Motion
sampling still waits for its timer before the final batch.

- A host harness compiles the actual collector with narrow platform stubs and
  function-call instrumentation. The original code fails the single-frame
  assertion. The corrected code passes for no sources, battery only, motion
  only, sparse daily health batches, and pending motion sampling.
- All 32 JavaScript protocol checks and the existing C/day-window/button checks
  pass alongside that regression.
- SDK 4.33.1 builds all six targets. Diorite disassembly confirms that the
  collector no longer calls itself.
- On a restarted Diorite emulator, the corrected package accepts the same empty
  capture request and remains in its collecting view; screenshots and Back
  continue working. A subsequent battery-only capture remains responsive too.
- These are synthetic watch-only checks. They do not establish a complete native
  companion exchange, real health data, physical-device safety, or recovery.

The local development PBW hash is
`240318421c8750f83b4bea625c7cc4ca77a22b244a814d4acf8d1221ab8acbb9`.
It retains development version 1.3.0 and must not replace the published artifact.
A future release needs its own incremented version, rebuilt Android bundle,
provenance, and separate acceptance evidence before the warning is removed.

Remaining investigation: confirm the physical watch model/firmware and exact sideload/launch/capture trigger; inspect
available device logs without reinstalling. The native installer also launches
after adding a locker entry without waiting for watch synchronization; that
race is a separate unconfirmed lead, not a diagnosed cause.

## Companion reset call trace after owner clarification

The native Signal Station installer calls locker sideload and then launch; it
does not call `factoryReset` or firmware sideload. The direct factory-reset call
found in the companion UI is inside the watch debugging menu's explicit
confirmation dialog. Firmware downgrade and debug firmware sideload have
separate recovery-mode paths. This source inspection cannot establish which
packets the installed companion sent, nor rule out a firmware/transport fault.
No physical watch was reinstalled, reset, or reflashed during investigation.

## Reconnection and recovery trace

After the owner identified the Android companion as the likely removed app,
read-only inspection of companion commit `b60aa09d` found:

- `AndroidSignalStation` observes connection changes to remove stale runners,
  cancel an interrupted review, and update watch status. That observer does not
  install or launch the watchapp on reconnect.
- `TransportConnector` initializes BlobDB synchronization for a normal-mode
  connection. On a first connection to this companion, or the watch's
  `isUnfaithful` flag, `BlobDB.init` clears the databases whose `sendClear` is
  true before repopulating them from this companion. Those include app records,
  app configurations, and health parameters. WatchPrefs explicitly opts out.
  This is broader than installing one watchapp, but is not evidence of a full
  factory reset or proof that it caused the return to setup.
- `WatchOnboardingScreen` automatically starts the available firmware update
  when its connected device is classified as in recovery. Classification in
  `TransportConnector` includes running recovery firmware, missing recovery
  firmware where required, or firmware below 3.0. This could affect recovery
  after a fault; there is no evidence it ran during this incident.
- Firmware update auto-resume additionally requires a remembered interrupted
  update, resume capability, and watch-reported partial transfer state. It is
  not an unconditional update on reconnect.

Removing the Android companion can stop its connection, synchronization, and
recovery workflows; the report alone cannot distinguish those mechanisms. No
new causal fix or binary was produced from these leads. The installed device's
firmware version, event sequence, or retained logs are needed to narrow them
further. Do not reinstall on the recovered watch to obtain that evidence.

## Native companion comparison on isolated emulators

September 9 follow-up used the exact released lab 8 APK, a fresh Android emulator
profile, and a dedicated Diorite emulator. Neither emulator had provider keys.
No physical device was connected. The watch reports SDK firmware v4.3, git
`0e3c3fd`, dated November 22, 2016; this is not a verified match for the owner's
firmware. The emulator also lacks a recovery firmware slot, and the companion
explicitly exempts socket watches from the missing-recovery check. This test
therefore does not cover physical Bluetooth pairing or the recovery updater.

The SDK image has an empty serial number. Signal Station uses an empty watch ID
for Phone only, preventing selection of that emulator. A local relay supplied
only the synthetic serial `SS-EMU-00001` in its version response. All firmware,
platform and capability fields were preserved. This adjustment is part of the
test setup, not a companion code change or evidence about the owner's watch.

| Step | Observed result |
| --- | --- |
| Released APK connects to fresh Diorite emulator | Database synchronization completes; connection remains available. |
| Select emulator and tap Install watch app | Released PBW transfers and launches; native bridge reports connected and verified. |
| Enable only Watch battery and tap Capture readings | Released watchapp faults and exits to the app menu; phone initially waits for collection. Repeated with logging enabled and the fault recurs. |
| Install corrected development PBW through the companion's local developer connection | Same APK and same PKJS; only the corrected watch binary differs. |
| Repeat battery-only capture | Phone saves a ready record with one available reading. Watch shows the capture result and remains in its report view. Simulated battery value is 80 percent, not charging. |

The emitted fault line is preserved in [app-fault.txt](evidence/pebble-2-reset-20260909/app-fault.txt).
PC and LR are zero; the tool's automatic attribution of address zero to
`appinfo.auto.c` is not useful symbolication and is not retained as causal evidence.
The recursive stack growth is established independently by the failing host
regression and the released binary's disassembly.

The relay recorded **127 phone-to-watch packets, zero reset-endpoint packets,
and zero firmware/recovery transfers** across the comparison. Its three installs
transfer only app executable (0x85) and app resources (0x84). The initial install's
app-entry acknowledgement preceded launch in this run; the proposed installer
race was not reproduced. The full wipe remains unreproduced.

[Packet metadata and hashes](evidence/pebble-2-reset-20260909/summary.json),
[wire metadata](evidence/pebble-2-reset-20260909/wire.jsonl),
[released app after capture](evidence/pebble-2-reset-20260909/after-native-capture.png),
and [corrected capture result](evidence/pebble-2-reset-20260909/after-fixed-native-capture.png)
retain the comparison. The relay script in that directory is the exact local
harness, with fixed loopback ports and a disposable working directory; do not
use it with hardware. It records packet types and lengths, not chat or sensor
payloads. Full emulator logs and the disposable Android data image were archived
separately and are not included in this checkout.
The dedicated emulator processes were stopped after evidence collection.

## Firmware source cross-check

Current upstream source was inspected at commit
`6e9c7c29e1fd78ecb899127c5c6f28f33e5d1488`, separately from the older SDK image:

- [BlobDB clear handler](https://github.com/coredevices/PebbleOS/blob/6e9c7c29e1fd78ecb899127c5c6f28f33e5d1488/src/fw/services/blob_db/endpoint.c)
  calls `blob_db_flush` for the requested database. An invalid database number
  is rejected by [the API](https://github.com/coredevices/PebbleOS/blob/6e9c7c29e1fd78ecb899127c5c6f28f33e5d1488/src/fw/services/blob_db/api.c).
- [The reset endpoint](https://github.com/coredevices/PebbleOS/blob/6e9c7c29e1fd78ecb899127c5c6f28f33e5d1488/src/fw/kernel/util/fw_reset.c)
  distinguishes normal reset, core dump, recovery, and factory reset. The latter
  calls the separate factory-reset routine.

This supports distinguishing synchronization from a factory-reset request; it
cannot exclude a fault in the unknown firmware running on the owner's watch.
No replacement PBW or APK was published and the installation hold remains.
