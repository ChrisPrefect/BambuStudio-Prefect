# Prefect 2.9.2.62 Windows startup build

Source commit 2692176d27f74c494e8cee5c25cb4be5bfd3fb45 on v02.09.02.62, tree de86ecdff1a2e4fc3d79ba9fa06712fcccdc0057.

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
