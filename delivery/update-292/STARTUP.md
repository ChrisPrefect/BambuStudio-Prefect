# Prefect 2.9.2.62 Windows AMS and startup build

Source commit 53d63766df239643cae77ed402d8f8ca27463c55 on v02.09.02.62, tree cd26921606bdfbf87fc20a1d13c039d7ea774034.

This branch carries a source update in the existing delivery format. In a
fresh disposable checkout of delivery/ams-layout-292, run
    python -B delivery/update-292/restore.py
to load the verified base and deltas. This checks out the source in
detached HEAD state. Create a local branch there before making changes.
The same steps are used by the Windows workflow in this branch.

# Project filaments and delayed AMS sync

The four columns in the Prepare sidebar show the physical tray order once
Studio has a live status. The first two standard AMS rows have separate
tints and text labels. Gaps stay empty. Unmatched project materials and
mixtures remain available under the racks. Before a connection, the
project palette stays usable without claiming a live slot.

The material colour fills the closed field. The popup retains full preset
names. Click the face to assign the material to a selected object or part,
click its arrow to choose a different preset, Shift-click to change colour
or right-click for filament actions. Changing a project field doesn't
change the spool registered on the printer. Edit the physical tray on
the Device page to change the printer's record.

## Porting checks

* Keep the physical row order independent of the one-based filament IDs
  used in the model. Check PresetBundle::sync_ams_list, the sidebar in
  Plater.cpp, PrefectFilamentGrid.ipp and PresetComboBoxes.cpp together.
* Keep the full preset names and the colour editor available. Check both
  themes, warnings and the second line for multi-diameter machines.
* Compile tests/prefect/filament_layout_test.cpp with C++17 and assertions
  enabled. Run the existing filament sync tests as well.
* Open a 3MF before LAN connects. Check objects, parts, paint, support,
  multi-diameter choices and mixed materials after connection. Test missing
  materials, two indistinguishable spools and a changed slot order. The
  automatic path can only rebind a complete one-to-one import. A delayed
  sync can add new physical slots and shift the virtual tail without
  replacing existing model material IDs.
* Use the opt-in PREFECT_STARTUP_TRACE to check startup.material events
  for nozzle diameters in micrometres, mapped and mixed counts, object
  assignments and clicks. Keep test profiles and traces private.
* Recheck that a late status during loading, slicing or shutdown cannot
  start an overlapping sync. Test a selector and incomplete tool reports.
  Never use a print or a change to physical spool settings for this check.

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
