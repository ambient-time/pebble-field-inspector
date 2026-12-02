# Pebble 2 incident source findings

Historical source findings, September 9, 2026. These findings add no physical
device evidence. The [incident investigation](pebble-2-reset-investigation.md)
retains the emulator comparison and packet metadata; see
[later release evidence](home-release-2026-09-15.md) for subsequent distribution.

## Findings checked against source and saved evidence

The recursive collector is a concrete defect; the reported settings wipe
remains unexplained. I reran `npm run test:client`: all 32
protocol checks and the C, date-window, button, sparse-capture, and contract
checks pass. The original-versus-corrected emulator comparison remains the
evidence for the capture crash; source inspection adds no hardware validation.

First-pair synchronization is a product risk. In the
companion, `TransportConnector` derives `previouslyConnected` from the local
watch record. `BlobDB.init` clears databases when that value is false or the
watch reports `isUnfaithful`. `BlobDatabase.WatchPrefs` opts out, but app records,
app configurations, and health parameters do not. A separate companion can
therefore change more watch state than installing Signal Station alone.

I rehashed every file listed in the saved evidence summary and independently
recounted the packet metadata: all hashes match; there are 127 outbound packets
and no reset-endpoint packets. The clear requests target databases 0–11 and
255. The invalid sentinel inherits `sendClear = true`; that is an unnecessary
protocol request to remove in a future correction. The inspected upstream
`blob_db_flush` rejects invalid IDs with `E_RANGE`. This does not establish the
behavior of the owner's unknown firmware, or make ID 255 a diagnosed wipe cause.

The install path still launches after locker insertion without waiting for
watch synchronization. This deserves an isolated ordering test, but the saved
trace shows acknowledgement before launch. The trace does not establish it as
the incident's cause.

## Interpretation limits

- The collector has a finite 20-stage path. Its measured 232-byte frame and
  retained recursive calls establish the defect without assuming stack capacity.
- App/configuration loss is a possible explanation for the reported setup screen.
  That hypothesis does not dismiss the owner's confirmed erased-settings report.
- Connecting the recovered watch can initiate writes before log collection.
  Existing exported logs or owner-provided firmware details are suitable inputs.
- No crash-to-recovery firmware transition was observed. The socket emulator
  excludes that recovery path.

## Next investigation and release decision

1. Seed an isolated emulator with app/configuration records and identifiable
   watch preferences. Compare ordinary reconnect, first connection, and
   unfaithful reconnect; capture both protocol responses and visible state.
2. Use transport fakes to delay locker acknowledgements and exercise recovery
   classification. Assert which app, reset, and firmware operations are emitted.
3. Use existing incident logs and the owner's event sequence/firmware details
   to decide which isolated reproduction is relevant. Do not reinstall on the
   recovered watch to obtain those facts.

My recommendation is to separate Signal Station's application features from
watch-management ownership before another public pairing build. Whether that
uses an existing companion bridge or a restricted fork needs a capability
check; this source inspection does not establish that an existing bridge supports
every required feature. Keep the installation hold. No Android/watch code, package,
public download, or physical device changed during this review.
