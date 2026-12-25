# XQTL Optimision

A cautious Windows 10/11 PC diagnostics and reversible-tuning utility. The app includes Byte, its animated floating bear companion.

## What's in this release

- Dark purple/blue desktop interface with sidebar navigation and quick actions.
- Animated Byte bear mascot in the sidebar and a welcome panel on the dashboard.
- PC diagnostics and basic bottleneck indicators (not a promise of FPS gains).
- Read-only system information, startup inventory, network checks and temporary-file size scan.
- Limited optional Windows settings: Game Mode preference, background Game DVR capture preference, and the built-in High Performance power scheme if Windows exposes it.
- Previous registry values and active power scheme are recorded in `%LOCALAPPDATA%\XQTL Optimision\recovery_state.json` for Undo.
- Restore-point request (requires running elevated and Windows System Protection enabled).

## Safety commitments

- Does not disable Microsoft Defender or Windows Firewall.
- Does not overclock, change voltage, fan curves, driver/kernel settings or process priorities.
- Does not delete files. Cleanup is scan-only because deletion cannot be reliably undone.
- Does not silently apply optimizations; each available change asks for confirmation.
- Does not require administrator rights for normal use. Only Windows restore-point creation asks for elevation.
- Undo restores recorded registry values and the previous power scheme. If Windows refuses a restore, the failed recovery item remains in the recovery file for another attempt.

A restore point is not a substitute for personal-file backups. Registry/power rollback cannot reverse unrelated changes made by Windows or other software. If another app changes the same setting after XQTL, review before restoring.

## Build the Windows EXE

On Windows 10/11, install Python 3.10+ from python.org and enable the Python launcher (`py`). Then:

1. Extract the ZIP.
2. Open PowerShell in the extracted `XQTL-Optimision` folder.
3. Run:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\BUILD-WINDOWS.ps1
```

The script runs tests and syntax checks first, installs PyInstaller and Pillow, then creates `dist\XQTL-Optimision.exe` as a one-file, windowed executable with the bear artwork and app icon bundled.

Launch as a standard user. Do not routinely run as administrator. Windows SmartScreen may show a warning because this locally built app is not code-signed; only run a build you created from this source and inspected.

## How to verify it works

1. Run `py -3 -m unittest -v test_xqtl.py` before building.
2. Launch the EXE and confirm the Byte mascot floats gently in the left sidebar.
3. Run Optimizer scan and export a system report; scans must not change settings.
4. Record current Game Mode, Game DVR and active power-plan settings.
5. Apply only one optional setting after reading its confirmation dialog.
6. Check the Windows setting changed as expected.
7. Use Undo XQTL Changes and verify the original setting is restored.
8. Reboot if Windows requests it, then repeat the verification.
9. For performance validation, use the same game, scene, resolution and graphics settings; compare average FPS and 1% lows across several runs. Do not assume a tweak helped based on one run.

## Build/testing limitation

This project can be source-tested in non-Windows environments, but the Windows executable must be built and exercised on Windows. The Linux development environment cannot validate Windows registry behavior, Windows APIs, SmartScreen reputation, or actual in-game performance. Do not treat the EXE as release-verified until the above Windows tests pass on target PCs.

## Build the EXE using GitHub Actions (no Windows PC needed for the build)

This repository includes `.github/workflows/build-windows.yml`. To use it:

1. Create a GitHub account and a **private** repository named `XQTL-Optimision`.
2. Upload the contents of this project to that repository (including the hidden `.github` folder).
3. Open the repository's **Actions** tab and enable Actions if GitHub asks.
4. Select **Build XQTL Optimision for Windows**, choose **Run workflow**, and run it on the default branch.
5. Wait for the workflow to finish. Open the successful run and download the `XQTL-Optimision-Windows-x64` artifact. It contains `XQTL-Optimision.exe`.

The workflow runs the project's automated tests and syntax check on a GitHub-hosted Windows machine before packaging. A successful build proves that the tests passed and the EXE was produced; it does **not** prove that every Windows setting change works on every PC or that gaming FPS improves. Test the EXE on a Windows 10/11 machine using the verification steps above. The EXE is unsigned, so Windows SmartScreen may warn; only run builds from source you trust. Do not disable SmartScreen or antivirus to run it.
