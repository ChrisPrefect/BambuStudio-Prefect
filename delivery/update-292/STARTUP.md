# Prefect 2.9.2.62 Windows AMS and startup build

Source commit 7426561bd04f9737ba63eda6bf67c457c962087a on v02.09.02.62, tree 477068ab2dfa416a310f93ee329416ad285ef0d1.

This branch carries a source update in the existing delivery format. In a
fresh disposable checkout of delivery/ams-outbox-292, run
    python -B delivery/update-292/restore.py
to load the verified base and deltas. This checks out the source in
detached HEAD state. Create a local branch there before making changes.
The same steps are used by the Windows workflow in this branch.

# LAN device palette for X2D

This supersedes the project-row controls in AMS-LAYOUT.md for an X2D with Prefect automatic filament sync enabled. Other machines retain the existing sidebar. No cloud connection or extra networking library is required.

## Controls

See [F21 – local rolls](ROLLS.md) for the current body-click action. When connected, click a slot to enter a number, or Ctrl-click to assign it to selected geometry. The four quick choices below still apply to the arrow menu.

* Read each row from left to right in physical slot order. The printer supplies the two nozzle diameters. A saved snapshot is explicitly labelled until live status arrives. Empty slots keep their positions. Virtual mixes stay below the physical trays.
* Insert the spool and wait for detection. Open the arrow to choose Generic PLA, Generic PETG, Generic TPU for AMS or Generic ASA in this order, subject to the connected nozzle and material checks. Each submenu offers swatches, a custom colour and the current colour if known. Shift-click to change only the colour of one of these materials.
* The ellipsis and right click open the original filament actions immediately for the matched slicing preset. The arrow and the material submenus edit the physical tray. Ctrl-click assigns the matched spool to selected geometry when click assignment is enabled.
* Apply the four-profile filter only to manual choices in the sidebar. The printer can report any RFID material, including Bambu Lab spools. Preserve the full preset bank for recognition, slicing and imported projects.
* The X2D device definition disables setting nozzle information. Configure the physical hotends on the machine. RFID values come from the tag. Pending reads, empty slots, calibration and print restrictions block manual edits.

## Sync contract and porting

Keep the device controls in PrefectDevicePalette.ipp together with the shared AMSMaterialsSetting.cpp material checks. A direct selection rechecks device identity, live tray and material availability after any modal warning. It calls the existing AMS command only on explicit selection. Confirmation requires matching live material and RGB on the original tray. The UI requests status and times out after 12 seconds. It never retries an unconfirmed write.

## Offline choices

While disconnected, click the field or the arrow of a known tray to select the spool and colour. Use only AMS-compatible TPU. An ordinary soft TPU and the AMS material use different profiles. The small clock marks a local choice. Pick again to replace it or use “Vormerkung löschen” to cancel. These choices are held in the local Studio profile, outside 3MF files. They do not replace a slicing preset or the confirmed printer values.

On reconnect the queue waits for a new LAN status from the same machine, a detected spool and an idle printer. It re-resolves settings and temperatures for the actual nozzle, checks the original physical address, and consumes one choice before attempting to send. A matching result needs no command. A conflicting spool or RFID tag cancels the choice. Both immediate and delayed writes run the normal compatibility checks. The two nozzle values are read-only, taken from printer status or its last snapshot. No queued operation sets a nozzle.

Plater.cpp retains stock model preset storage, mix recipes and undo history. Its hidden slicing indices may differ from physical slot order. Only previously matched, unchanged entries may follow a slot during reconciliation. Project load, automatic sync and model assignment cannot call the palette sender. Preserve the non-destructive reconciliation branch in PresetBundle.cpp when porting.

For the Windows build use STARTUP-WINDOWS.md and the normal BambuStudio_app_gui target. Run tests/prefect/device_slots_test.cpp and tests/prefect/queued_ams_test.cpp with assertions enabled, the other Prefect tests and check_manifest.py. Test a cached and disconnected launch, then reconnect and inspect both AMS rows, mixed models, nozzle order and the ellipsis menu. Exercise the fake sender and timeout tests before an explicitly authorized live write. Never include profile or device data in a public delivery.

# Windows editor startup

On an existing installation with both network DLLs, the local editor reads
the saved preset directory, builds Prepare and then starts the plug-in.
The device and user managers exist from startup. Keep their identities when
connecting the agent. URI launches, the G-code viewer, first-run setup and
missing plug-ins use the synchronous path. Setting PREFECT_SYNC_NETWORK_START=1
for a single process selects that path for comparison.

## Porting

- Keep module certificate checks in NetworkAgent::load_network_library.
  Only the UI thread binds the function table, installs callbacks and starts discovery.
  Configure the private agent before returning it from the worker. An early
  close must be able to destroy it safely. Join pending work before unloading.
- Preserve the startup, slice and send version checks, privacy and update
  checks, and the busy guards for automatic printer and filament sync.
- Recheck the current upstream glyph ranges. The ImGui change only signals
  missing ideographs. The host rebuilds the atlas between frames. Remove
  that pair of changes together if upstream implements dynamic glyph loading.
- Verify the first visit to Home, Project, third-party printer UI, and
  Preview. Check that later bed types load their own artwork. Keep the
  print configuration as the source of nozzle rules if upstream starts
  using fields other than printer_model.

## Regression test

Use a separate local profile and a small local model. Set PREFECT_STARTUP_TRACE
only in the test process to an absolute output file you own. Each line records
the Windows tick count, event and elapsed milliseconds. Measure from process
creation through the first presented Prepare frame and sustained input
responsiveness. Include file-import time separately.

Compare startup.slice.start and startup.slice.done with startup.network.load,
startup.network.create and startup.network.attached. Attachment confirms plug-in
activation. Check actual printer connectivity separately. Test closing
during both worker phases and after attachment. Repeat without the plug-in
using a disposable profile. No device command is required.

## BBL system preset file cache

Windows caches only the source JSON bytes for the three parallel system
preset lists. Machine model discovery and user presets always use their
source files. Each load still runs the original JSON parser, inheritance
resolution, checks and substitutions. The per-profile cache is disposable.
A miss reads the files once and replaces cache/prefect-bbl-v1.bin after
checking the directory metadata again. Never distribute a profile cache.
Set PREFECT_DISABLE_PRESET_CACHE=1 for a single process to bypass the cache.

Cache hits require the same relative names, file identities, timestamps,
sizes, volume IDs and a matching CRC for the full block with that metadata.
An unavailable directory snapshot falls back to the regular loader. On a
new upstream release, check the three list names, directory layout, text
encoding and the scope of PrefectJsonInput before carrying the change over.
If the vendor starts signing individual files, enforce those checks for
every input path before enabling the cache.

Compile tests/prefect/windows/preset_cache_test.cpp with C++17, assertions
enabled, the source include root (src), Boost headers and the same TBB
headers and library as libslic3r. Pass a new scratch path on local NTFS.
Check the startup.presets.cache_rebuilt, cache_hit and cache_bypass events
in the application too. Compare a model slice on a hit and on a direct read.

## Early close

Use a separate, unmodified project in the test profile. Request a regular
close at startup.network.load, startup.network.create, and immediately
after startup.network.attached (including a direct 3MF launch). Assert exit
code zero in each case. Verify that cancellation of a save prompt still
keeps Studio running. The closing flag belongs after the veto checks.
When carrying over version checks, guard the asynchronous response, the
error path and the queued UI action against an accepted close request.
