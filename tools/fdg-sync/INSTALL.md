# FDG daily sync — one-time install

Keeps the local main checkout in step with `origin/main` on GitHub once a day, per the CLAUDE.md standing rule "GitHub is the single source of truth — pull before work, push after updates."

## What the script does

- Runs only on `main`; other branches are ignored.
- Aborts if there are uncommitted changes.
- Fast-forward pull only. If `main` has diverged, it stops and logs it — never merges, never rewrites.
- Pushes any local commits ahead of `origin/main` (never `--force`).
- Logs every run to `%LOCALAPPDATA%\FDG\sync-daily.log`.

## Register with Windows Task Scheduler

Open a **PowerShell** window as the current user (no admin needed) and run:

```powershell
$script = 'C:\Users\FraNc!s\Documents\Obsidian\FDG Knowledge Repository\tools\fdg-sync\sync-daily.ps1'
$action  = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -ExecutionPolicy Bypass -File `"$script`""
$trigger = New-ScheduledTaskTrigger -Daily -At 7:30am
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName 'FDG Daily Sync' -Action $action -Trigger $trigger -Settings $settings -Description 'Pull + push FDG Knowledge Repository main once a day'
```

Pick a time the workstation is normally on. The task uses `StartWhenAvailable`, so if the PC is off at 07:30 it runs when it next wakes.

## Verify

```powershell
Get-ScheduledTask -TaskName 'FDG Daily Sync'
Start-ScheduledTask -TaskName 'FDG Daily Sync'
Get-Content "$env:LOCALAPPDATA\FDG\sync-daily.log" -Tail 30
```

## Remove

```powershell
Unregister-ScheduledTask -TaskName 'FDG Daily Sync' -Confirm:$false
```

## Why no automatic conflict resolution

Divergent history on a public repository can only be resolved from facts the script does not have. Automation that picks sides in a divergence can silently drop a commit. If the log shows `skip: main has diverged`, settle it by hand (`git pull --rebase`, `git merge`, or whatever the specific situation calls for), then commit and let the next scheduled run push.
