# Steady

**A calmer, offline workspace for planning, focus, habits and reflection.**

Steady is a free, local-first desktop planner built with Python, PySide6 and SQLite. It brings daily planning, to-dos, timetables, habit tracking, focus sessions, reminders, progress and reflection into one private workspace.

Your planner data stays on your computer. Steady does not require an account or a cloud service.

<p align="center">
  <img src="screenshots/dashboard.png" alt="Steady dashboard" width="100%">
</p>

<p align="center">
  <a href="https://github.com/kartikjbsky/Steady/releases/latest">Download Steady 1.2.1</a>
  ·
  <a href="https://github.com/kartikjbsky/Steady/releases/tag/v1.2.1">Release notes and checksums</a>
  ·
  <a href="mailto:kartikjbsky@gmail.com">Contact</a>
</p>

---

## Download Steady 1.2.1

Choose the package for your operating system. The release includes platform-specific SHA-256 checksum files so you can verify downloads.

| Platform | Download | Checksum |
|---|---|---|
| Linux x86_64 | [Steady-1.2.1-Linux-x86_64.tar.gz](https://github.com/kartikjbsky/Steady/releases/download/v1.2.1/Steady-1.2.1-Linux-x86_64.tar.gz) | [SHA256SUMS-Linux-x86_64.txt](https://github.com/kartikjbsky/Steady/releases/download/v1.2.1/SHA256SUMS-Linux-x86_64.txt) |
| Windows x64 | [Steady-1.2.1-Windows-x64.zip](https://github.com/kartikjbsky/Steady/releases/download/v1.2.1/Steady-1.2.1-Windows-x64.zip) | [SHA256SUMS-Windows-x64.txt](https://github.com/kartikjbsky/Steady/releases/download/v1.2.1/SHA256SUMS-Windows-x64.txt) |
| macOS Apple Silicon | [Steady-1.2.1-macOS-arm64.zip](https://github.com/kartikjbsky/Steady/releases/download/v1.2.1/Steady-1.2.1-macOS-arm64.zip) | [SHA256SUMS-macOS-arm64.txt](https://github.com/kartikjbsky/Steady/releases/download/v1.2.1/SHA256SUMS-macOS-arm64.txt) |
| macOS Intel | [Steady-1.2.1-macOS-x86_64.zip](https://github.com/kartikjbsky/Steady/releases/download/v1.2.1/Steady-1.2.1-macOS-x86_64.zip) | [SHA256SUMS-macOS-x86_64.txt](https://github.com/kartikjbsky/Steady/releases/download/v1.2.1/SHA256SUMS-macOS-x86_64.txt) |

### Installation

- **Linux:** Extract the archive, open a terminal in the extracted `Steady-Linux-x86_64` folder and run `./install.sh`. This creates an application-menu entry. To run without installing, use `./app/Steady`.
- **Windows:** Extract the complete ZIP folder and launch `Steady.exe`. Keep the supporting files and folders together. The optional `Create-Shortcut.ps1` script can create a desktop shortcut.
- **macOS:** Extract the ZIP and move `Steady.app` into Applications. The included `README-macOS-FIRST.txt` explains the first-launch security notice.

**Platform security notes:** The Windows build is not Authenticode-signed, so SmartScreen may show an unfamiliar-app warning. The macOS builds are not Developer ID signed or notarized, so Gatekeeper may require you to approve the app before opening it. These are unsigned builds; download them only from this official repository.

---

## What you can do with Steady

- **Daily Plan:** Plan tasks by date, set priorities and estimates, update task status, and carry tasks forward from another day.
- **To-do Checklist:** Keep one-off tasks and deadlines separate from date-based planning.
- **Timetables:** Create and manage multiple named weekly timetables, each with its own schedule and editable time blocks.
- **Habits:** Build routines with custom schedules, categories, reminders and historical check-ins. Pause, archive and restore habits when your routine changes.
- **Calendar:** See daily task and habit progress across the month, and jump from a date directly into its plan.
- **Focus:** Use a configurable focus timer, breaks and task-linked focus sessions. Review completed, stopped and interrupted sessions.
- **Reminders:** Set one-off or recurring reminders, snooze notifications and use the bundled alarm sound.
- **Progress:** Review task and habit completion, focus time and trends across selectable date ranges.
- **Reflection:** Keep a dated journal with optional mood, energy and working-state notes. Review missed tasks and habits without punitive scoring.
- **The Spark Space:** A space for inspiration, including a built-in ADHD productivity field guide that remains available offline.

Steady is designed to support flexible routines, not enforce a single productivity system.

## Your data stays yours

Steady stores planner information in a local SQLite database in your operating system's per-user application-data directory—not inside the application bundle or beside the downloaded installer.

- No account or cloud sync is required.
- Each installation starts with its own local planner data.
- Application updates do not replace the database.
- Backups are stored separately in a `backups/` directory beside the database.
- Settings includes tools for local data, backups and exports.

Keep the same application identity between versions so existing installations continue using the same data directory. Before updating, create a backup from **Settings → Local data, backups & exports**. Do not delete or manually replace the live database.

Scheduled reminders require Steady to be running. Operating-system notifications while the application is closed are not currently included.

---

## Screenshots

### Dashboard

<p align="center">
  <img src="screenshots/dashboard.png" alt="Steady dashboard showing the planning workspace" width="100%">
</p>

---

## Build from source

Steady is written in Python and uses PySide6 for its desktop interface and SQLite for local storage. The packaged application is built with PyInstaller.

### Requirements

- Python 3.11 or newer
- Git
- A supported desktop environment for the operating system you are building on

### Set up a development environment

```bash
git clone https://github.com/kartikjbsky/Steady.git
cd Steady
python -m venv .venv

# Linux / macOS
source .venv/bin/activate

# Windows PowerShell:
# .venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m steady
```

Run the test suite:

```bash
python -m pytest -q
```

### Build a package locally

Build on the operating system you are targeting. PyInstaller builds are platform-specific and are not cross-compilers.

```bash
python packaging/build_app.py
python packaging/package_release.py
```

The resulting installer archive and SHA-256 checksum are written to the `release/` directory.

### Automated release builds

The GitHub Actions workflow in `.github/workflows/release.yml` builds Linux x86_64, Windows x64, macOS Apple Silicon and macOS Intel packages on native runners. To publish a new release, update the application version, run the tests, merge the release changes into `main`, and push an annotated version tag such as `v1.2.2`. The workflow builds the platform packages and publishes a GitHub Release when all required jobs succeed.

---

## Project structure

```text
steady_app/
├── .github/workflows/       # Automated test and release workflows
├── packaging/               # PyInstaller builders and platform installers
├── screenshots/             # Project screenshots
├── src/steady/
│   ├── assets/              # Bundled images, sounds and other assets
│   ├── database/            # SQLite schema and migrations
│   ├── repositories/        # Database access
│   ├── services/             # Reusable application logic
│   └── ui/                   # Main window, themes and pages
├── tests/                   # Automated test suite
├── pyproject.toml
└── README.md
```

The current database schema version is **7**. Database migrations are managed by the application; do not edit the live database manually.

## Contact

**Steady**  
Created by Kartikkumar Bagilavaidya  
Email: [kartikjbsky@gmail.com](mailto:kartikjbsky@gmail.com)

For feedback, suggestions or bug reports, please use the contact email or the feedback form available from the application.

## Licensing and third-party notices

Steady is distributed free of charge. The repository does not currently declare an application-specific open-source licence for the Steady source code. Do not assume that public availability of this repository grants permission to reuse, modify or redistribute the application source.

The packaged application includes third-party components with their own licence terms. Review [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and the applicable upstream licences before redistributing modified builds. PySide6/Qt for Python has LGPLv3/GPLv3 and commercial licensing options; obligations depend on the components and manner of distribution. The macOS and Windows packages are currently unsigned as described above.

---

**Current release: [Steady 1.2.1](https://github.com/kartikjbsky/Steady/releases/tag/v1.2.1)**  
