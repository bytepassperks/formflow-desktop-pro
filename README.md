# FormFlow Desktop Pro

**Network & Environment-Aware Registration Workflow Testing Studio (Windows)**

A Windows desktop application that automates configurable registration workflow testing across websites while allowing controlled browser environment variation, VPN switching via installed clients, and exporting structured debug telemetry logs for troubleshooting automation behavior.

## Intended Use Cases

- QA testing
- Onboarding pipeline simulation
- Browser workflow testing
- Network condition testing
- Automation research

> **NOT** intended to bypass protections.

---

## Features

### 1. Multi-Profile Browser Isolation Engine
Each workflow runs in an isolated Playwright persistent browser context with its own cookies, localStorage, sessionStorage, cache, and fingerprint seed.

### 2. Parallel Workflow Execution Engine
Run 1–5 simultaneous workflows using asyncio task pools with credential, workflow, and VPN location queues (round-robin scheduling).

### 3. Browser Environment Simulation Layer
Each profile optionally randomizes: timezone, locale, viewport size, user agent, color scheme, and language header.

### 4. VPN Rotation Scheduler
Auto-detects installed VPN clients (NordVPN, Surfshark, ExpressVPN) by scanning Program Files, PATH, and registry entries. Supports connect, verify IP change, rotate locations, and timeout abort (20s default).

### 5. Smart Workflow Retry Engine
Automatically retries on timeout, selector failure, navigation failure, form validation rejection, and network errors. Configurable max retries (default: 2). Switches VPN location between retries.

### 6. CAPTCHA Detection Monitor
Detects reCAPTCHA, hCaptcha, and generic captcha patterns. On detection: pauses workflow, captures screenshot, logs event, notifies UI. Does **NOT** bypass CAPTCHA.

### 7. Structured Debug Logger
Full JSON telemetry covering 30+ event types across app lifecycle, browser, selector, VPN, network, CAPTCHA, and retry categories. Written to `logs/debug_session.json`.

### 8. Screenshot Debug Capture Engine
Automatic screenshot capture on workflow failure, selector missing, captcha detected, and timeout. Saved to `logs/screenshots/`.

### 9. Network Snapshot Debugging
Captures public IP, timezone, user agent, locale, and viewport per execution. Stored in `logs/network_snapshot.json`.

### 10. UI Debug Panel
Live event stream, current selector activity, VPN status, retry counter, IP detection status. Buttons for export, screenshots, error copy, and bundle generation.

### 11. Troubleshooting Bundle Generator
Packages all debug artifacts (`debug_session.json`, `errors.log`, `network_snapshot.json`, screenshots, `session_config.json`) into a `debug_bundle.zip`.

### 12. Execution Timeline Viewer
Vertical timeline log stream showing VPN connections, IP verification, browser launch, selector fills, form submissions, and results — for fast visual debugging.

### 13. Results Dashboard
Summary cards (total, success, failed, CAPTCHA) and detailed table with per-profile execution results.

---

## Project Structure

```
formflow-desktop-pro/
├── main.py                         # Application entry point
├── formflow.spec                   # PyInstaller build spec
├── requirements.txt                # Python dependencies
├── config/
│   ├── __init__.py
│   └── settings.py                 # App settings and data classes
├── ui/
│   ├── __init__.py
│   ├── main_window.py              # Main application window
│   ├── config_panel.py             # Workflow/credentials/VPN config
│   ├── debug_panel.py              # Debug console with live events
│   ├── timeline_panel.py           # Execution timeline viewer
│   ├── results_panel.py            # Results summary and table
│   └── styles.py                   # Application stylesheet
├── automation/
│   ├── __init__.py
│   ├── profile_manager.py          # Browser profile isolation
│   ├── environment_simulator.py    # Environment randomization
│   ├── workflow_runner.py          # Core workflow executor
│   ├── workflow_scheduler.py       # Parallel execution engine
│   ├── retry_engine.py             # Smart retry with VPN rotation
│   └── captcha_detector.py         # CAPTCHA detection monitor
├── vpn/
│   ├── __init__.py
│   └── vpn_manager.py              # VPN detection and rotation
├── debug/
│   ├── __init__.py
│   ├── debug_logger.py             # Structured JSON telemetry
│   ├── screenshot_manager.py       # Failure screenshot capture
│   ├── network_snapshot.py         # Network state capture
│   └── bundle_exporter.py          # Debug bundle zip generator
├── utils/
│   ├── __init__.py
│   └── helpers.py                  # Shared utility functions
├── profiles/                       # Browser profile data (gitignored)
├── logs/                           # Debug logs and screenshots
│   └── screenshots/
├── bundles/                        # Exported debug bundles
└── config/                         # Session configuration
```

---

## Installation

### Prerequisites
- Python 3.10+
- Windows 10/11 (for full VPN and PyInstaller support)

### Setup

```bash
# Clone the repository
git clone https://github.com/bytepassperks/formflow-desktop-pro.git
cd formflow-desktop-pro

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium
```

### Run

```bash
python main.py
```

### Build Executable

```bash
pyinstaller formflow.spec
```

Output: `dist/FormFlowDesktopPro.exe`

---

## Configuration

### Workflow Steps JSON Format

```json
[
  {"action": "navigate", "url": "https://example.com/register"},
  {"action": "fill", "selector": "#email", "value": "{{email}}"},
  {"action": "fill", "selector": "#password", "value": "{{password}}"},
  {"action": "click", "selector": "#submit"},
  {"action": "wait", "timeout": 3000},
  {"action": "screenshot"}
]
```

### Credential Placeholders
Use `{{email}}`, `{{password}}`, and `{{field_name}}` in step values — they are auto-replaced from the credential entries.

### Fingerprint Seed Format

```json
{
  "timezone": "Europe/Berlin",
  "locale": "de-DE",
  "viewport": [1366, 768],
  "user_agent": "Mozilla/5.0 ...",
  "color_scheme": "dark",
  "language": "de"
}
```

---

## Debug Events Captured

| Category    | Events                                                                 |
|-------------|------------------------------------------------------------------------|
| App         | app_start, config_loaded, workflow_started/finished/failed             |
| Browser     | browser_launch, page_open, navigation_success/timeout, page_closed    |
| Selector    | selector_detected/missing, fill_attempt/success/failed                |
| VPN         | vpn_detected, connect_attempt/connected/failed, location_switched     |
| Network     | ip_check_started/success, ip_change_detected/failed                   |
| CAPTCHA     | captcha_detected, screenshot_saved, workflow_paused                   |
| Retry       | retry_started, attempt_number, success/failed                         |

---

## License

MIT
