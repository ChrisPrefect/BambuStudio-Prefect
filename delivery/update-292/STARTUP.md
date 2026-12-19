# Prefect 2.9.2.62 Windows startup build

Source commit b1e0e9b40d94bd2101f36f2c562c3ae94bff40a4 on v02.09.02.62, tree fc9467998685bc8165b2f3fa740fcd3b70f2c89c.

This branch carries a source update in the existing delivery format. In a
fresh disposable checkout of delivery/startup-292, run
    python -B delivery/update-292/restore.py
to load the verified base and deltas. This checks out the source in
detached HEAD state. Create a local branch there before making changes.
The same steps are used by the Windows workflow in this branch.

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
