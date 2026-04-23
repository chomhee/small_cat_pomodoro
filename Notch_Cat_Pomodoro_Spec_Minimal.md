# Notch Cat Pomodoro - Developer Spec (Minimal Edition, Windows Desktop)
## Windows desktop Pomodoro app with a single orange tabby pixel cat
### Version: 1.0-minimal - No session storage

---

## About this document

This is the complete, self-contained specification for building the minimal edition of Notch Cat Pomodoro for Windows desktop PCs. It includes everything a developer needs to implement the app from scratch:

- Full product and architecture specification
- Complete 16x20 pixel grid data for the orange tabby cat (Section 6.2)
- Palette remapping logic (Section 6.3)
- All animation, timer, and UI requirements
- `AppSettings` schema covering every configurable value (Section 14)

No external files, prototype code, or prior context are required.

This edition does not include session history storage, SQLite, CSV export, or state restore on relaunch.

---

## 1. Purpose

Build a Windows desktop Pomodoro companion app with a single pixel-art cat that lives in the system tray and optional always-on-top desktop widget, visually representing Pomodoro timer state.

This is not a free-roaming desktop pet.

The product should feel like a small productivity companion:
- warm
- quiet
- lightweight
- visually distinctive
- non-intrusive

The cat is a UI/state companion, not a toy game character.

---

## 2. Product summary

The app supports Pomodoro timing with two presets:

- `50/10`
- `25/5`

Expected behavior:

1. The user clicks the tray icon or opens the tray popup.
2. The user starts a focus session using the current preset.
3. A temporary bubble appears above the cat:
   - `Focus 50` for 50/10
   - `Focus 25` for 25/5
4. During focus, the cat visually tightens and becomes more alert.
5. When focus ends:
   - the app sends a Windows desktop notification indicating break time
   - the app transitions into break mode automatically
6. The app tracks completed focus sessions in memory only for the current app session. The count resets when the app quits.

Primary interaction surfaces:
- system tray icon
- tray popup
- optional small desktop widget
- optional compact control window

---

## 3. Non-goals

Do not build:

- SQLite or any on-disk session history
- CSV export
- Timer state restore after relaunch
- Daily/weekly session statistics
- Charts or summaries of past sessions
- Multi-cat habitat
- Draggable free-roaming cats
- Achievements, XP, or game loop mechanics
- Social interactions between cats
- Activity feed panel
- Multiple visible breeds
- Inspector side panel

---

## 4. Platform and app architecture

### Platform
- Windows desktop
- background utility app
- system tray entry point
- no traditional primary document window required

Implementation may use any Windows-appropriate desktop UI framework. The specification is framework-neutral and should not assume a macOS-only API.

### App style
- background utility
- compact tray interaction
- optional small always-on-top desktop widget
- optional floating compact control window for quick control

### High-level architecture

Core components:

- `NotchCatPomodoroApp`
- `PomodoroTimerViewModel`
- `TrayIconController`
- `TrayPopupView`
- `DesktopLaunchpadView`
- `DesktopWidgetView`
- `DesktopWindowCoordinator`
- `CatView`
- `PixelCatRenderer`
- `NotificationManager`
- `AppSettings` - owns all configurable values

### Source layout

- `NotchCatPomodoroApp.swift`
- `AppSettings.swift`
- `DesktopWindowCoordinator.swift`
- `DesktopLaunchpadView.swift`
- `DesktopWidgetView.swift`
- `PomodoroTimerViewModel.swift`
- `NotificationManager.swift`
- `PixelCatRenderer.swift`
- `CatView.swift`
- `TrayIconController.swift`
- `TrayPopupView.swift`

The filenames above are conceptual names. Equivalent Windows-appropriate filenames are acceptable if the implementation language or framework differs.

---

## 5. Character specification

### 5.1 Character identity

There is exactly one cat.

Character identity:
- orange tabby
- warm and friendly
- calm, not hyperactive
- visually readable at tiny size
- should feel like a quiet work companion

Do not randomize breed in this release.

### 5.2 Visual source of truth

The cat design uses a 16x20 pixel-art renderer. The complete pixel grid data is embedded in Section 6 of this document. No external files are needed.

Design rules:
- compact pixel cat silhouette
- orange tabby palette
- dark outline
- lighter face/chest highlights
- tiny nose
- blink logic
- sleepy/closed eye states
- subtle tail sway
- optional horizontal flip
- tiny rounded speech bubble

### 5.3 Pixel dimensions

Base grid:
- 16 columns x 20 rows

Recommended render scale:
- `2x` or `3x` (controlled via `AppSettings.catPixelScale`)

Suggested display sizes:
- desktop widget cat: `32x40 px` (2x) to `48x60 px` (3x)
- tray popup preview cat: can be slightly larger

The cat must remain crisp and pixelated. Do not anti-alias or blur it.

### 5.4 Palette

The default orange tabby palette is defined in `AppSettings`. The default values below must be used for the initial release:

```swift
struct CatPalette: Codable {
    var outline:   String = "#3e2810"
    var shadow:    String = "#a04000"
    var body:      String = "#dd8c30"
    var light:     String = "#f0b060"
    var vlight:    String = "#ffe8d0"
    var nose:      String = "#e08070"
}
```

---

## 6. Embedded design source - complete cat rendering data

This section is the canonical visual specification for the orange tabby cat renderer. The developer does not need any external files.

### 6.1 Base dimensions

```swift
let catGridWidth  = 16
let catGridHeight = 20
// pixelScale is read from AppSettings.catPixelScale (default: 2)
```

### 6.2 The orange tabby pixel grid - REF_ORANGE

This is the exact 16x20 source grid for the orange tabby cat. Each row is an array of 16 entries. `nil` means transparent (no pixel drawn).

Store this as `[[String?]]` in `PixelCatRenderer`. Indices: `grid[row][col]`, row 0 = top.

```swift
// REF_ORANGE: 16x20 orange tabby source pixel grid
// nil = transparent; hex strings = raw source colors (remapped at render time via palette)
let REF_ORANGE: [[String?]] = [
  [nil, nil, nil, nil, "#3e3c3d", nil, nil, nil, nil, nil, nil, "#38393b", nil, nil, nil, nil],
  [nil, nil, "#333333", "#4c3a24", "#d09c60", "#3e403b", nil, nil, nil, "#929395", "#4f3e2c", "#d9a363", "#41413f", nil, nil, nil],
  [nil, nil, "#323433", "#4f3a1f", "#e29d4f", "#a58b72", "#3f3d3e", "#3e3d39", "#3b3b3b", "#70665d", "#b58964", "#dc9d50", "#3e403b", nil, nil, nil],
  [nil, nil, "#323335", "#52381d", "#e59e46", "#bd8749", "#4b3a20", "#563610", "#4e3f28", "#816840", "#c58641", "#e19d52", "#3e403b", nil, nil, nil],
  [nil, nil, "#3f372a", "#563a13", "#e39e43", "#e1a042", "#9e622c", "#e2a346", "#9b651d", "#c98d45", "#e49f44", "#e0a048", "#50462b", nil, nil, nil],
  [nil, "#3d3f3e", "#cea56d", "#e3a143", "#e6a144", "#eb9d48", "#e09e3e", "#e0a23b", "#e3a045", "#d8a24c", "#e49f42", "#e19c3f", "#e0a046", "#3e3936", nil, nil],
  [nil, "#3d3f3e", "#8b6751", "#9c6628", "#d5a14d", "#403c31", "#eb9f41", "#ea9a41", "#e89d40", "#926c2d", "#4a3a21", "#e69a4c", "#966636", "#3f4038", nil, nil],
  [nil, "#3d3f3c", "#cca564", "#d29f5e", "#ffe1d4", "#e49d4b", "#de9d4b", "#4c4034", "#daa36a", "#dea148", "#d4a066", "#ffe5d7", "#e49d45", "#3b393e", nil, nil],
  [nil, "#3d3f3c", "#8f6a3d", "#9a661d", "#d5a261", "#e59f49", "#463a24", "#d4a66b", "#524116", "#997038", "#e09e4a", "#d7a05f", "#a1622d", "#3c413b", nil, nil],
  [nil, "#969497", "#55493b", "#73541d", "#e39c40", "#e1a046", "#936335", "#d7a246", "#9a6726", "#b37a37", "#e1a046", "#e0a049", "#745739", "#979589", nil, nil],
  [nil, nil, "#42382c", "#5a3b0f", "#e39d3e", "#e59e44", "#e4a03d", "#e59e44", "#e59e44", "#e49f42", "#e29f46", "#e0a049", "#47391f", nil, nil, nil],
  [nil, "#3b382f", "#b79361", "#c7883b", "#e49f44", "#e59e42", "#e49f44", "#e49f42", "#e29f44", "#e29f46", "#e29f44", "#e1a046", "#c08340", "#443b32", nil, nil],
  ["#3d3d3d", "#b68d57", "#dc9e47", "#e5a045", "#e3a045", "#e3a045", "#e29f44", "#e2a042", "#e29f44", "#e29f46", "#e29f44", "#e29f48", "#8a643f", "#c2883e", "#4a3a2b", nil],
  ["#383c3b", "#d9a051", "#e49e46", "#e79d44", "#e49f42", "#e49e48", "#e79b43", "#e2a147", "#e79c49", "#e6a144", "#e39e43", "#dfa03f", "#e69f45", "#8b653e", "#423934", nil],
  ["#3d3e40", "#d39e50", "#e4a244", "#e2a042", "#e1a044", "#e09f4b", "#453e38", "#503b38", "#493a33", "#947244", "#e29f46", "#df9f48", "#895d2e", "#bc8a4b", "#49402f", nil],
  [nil, "#50412a", "#d5a35e", "#dca34a", "#e2a145", "#c18d3a", "#b68b5e", "#3e413a", "#ac9470", "#b78c55", "#c58b37", "#c38b3e", "#bc8b51", "#4c3726", "#796042", "#3d3329"],
  [nil, "#33342f", "#c7b287", "#cea965", "#cea669", "#b79565", "#b59763", "#443e3e", "#ab9475", "#b29365", "#b3955f", "#b29364", "#b79160", "#42332c", "#7f562a", "#4b3923"],
  [nil, nil, "#393939", "#424041", "#40423f", "#41413f", "#3a3c39", "#4a4235", "#47362f", "#4f4335", "#473d34", "#483e34", "#443c39", "#83592f", "#ad7a45", "#4d402f"],
  [nil, nil, nil, nil, nil, nil, "#373d3d", "#8f633e", "#dc9f4c", "#b77c2e", "#a16421", "#e4a34f", "#875b34", "#c38f44", "#3f3533", nil],
  [nil, nil, nil, nil, nil, nil, nil, "#3c3e3b", "#403e3f", "#3f403b", "#403f3d", "#403f3d", "#3e403d", "#423e3f", nil, nil],
]
```

### 6.3 Palette remapping - how to convert REF_ORANGE to the final orange tabby

Use an orange-aware remapping function. Do not simply swap brightness buckets.

```swift
func remapOrange(hex: String, palette: CatPalette) -> String {
    let (r, g, b) = hexToRGB(hex)

    let isOutline = r < 80 && g < 70 && b < 60
    if isOutline { return palette.outline }

    let isDark = r < 130 || (Double(r) > Double(g) * 1.2 && g < 120)
    if isDark { return palette.shadow }

    let isLight = r > 220 || (g > 180 && b > 150)
    if isLight { return palette.vlight }

    let isMid = r > 180
    if isMid { return palette.body }

    return palette.light
}
```

Apply this function to every non-nil cell in `REF_ORANGE` at startup to produce the final color grid. Cache the result; do not re-remap on every frame.

### 6.4 Eye pixel locations

The eye pixels are hardcoded within the grid. During rendering, override these specific pixels based on `eyeState`:

| Eye | Row | Columns |
|-----|-----|---------|
| Left pupil | 6 | 5 |
| Right pupil | 6 | 9, 10 |

Eye rendering logic:

```swift
func applyEyeOverride(
    ctx: CGContext,
    eyeState: EyeState,
    cx: Int, ry: Int,
    pixelScale: Int,
    extraX: Int,
    palette: CatPalette
) {
    let isLeftPupil  = (ry == 6 && cx == 5)
    let isRightPupil = (ry == 6 && (cx == 9 || cx == 10))
    guard isLeftPupil || isRightPupil else { return }
    guard eyeState == .closed || eyeState == .sleep else { return }

    let px = cx * pixelScale + extraX
    let py = ry * pixelScale
    let lineH = eyeState == .sleep ? 2 : 1

    ctx.setFillColor(hexColor(palette.body).cgColor)
    ctx.fill(CGRect(x: px, y: py, width: pixelScale, height: pixelScale))

    ctx.setFillColor(hexColor(palette.outline).cgColor)
    ctx.fill(CGRect(x: px, y: py + pixelScale - lineH, width: pixelScale, height: lineH))
}
```

### 6.5 Tail animation - tailOffset application

The tail region starts at row 15. The `tailOffset` value shifts all pixels in rows 15-19 horizontally, with intensity scaling by distance from row 14:

```swift
let extraX = ry >= 15 ? Int(round(tailOffset * Double(ry - 14) * 0.3)) : 0
ctx.fill(CGRect(x: cx * pixelScale + extraX, y: ry * pixelScale, width: pixelScale, height: pixelScale))
```

`tailOffset` should be animated smoothly via a sine wave or spring. See Section 7 for per-state amplitude values.

### 6.6 Renderer signature

```swift
func renderCat(
    into context: CGContext,
    eyeState: EyeState,
    tailOffset: CGFloat,
    flipX: Bool,
    emotion: CatEmotion,
    palette: CatPalette,
    pixelScale: Int
)
```

Render approach:
- Use a low-level drawing surface such as `CGContext`, `Canvas`, or an equivalent framework-native drawing API.
- Do not render the cat as a tree of rectangle widgets.
- Redraw only when the visual key `(eyeState, tailOffset, emotion, flipX)` changes.
- Perform one draw pass over all 20 rows.

### 6.7 Speech bubble styling

```swift
struct CatBubbleStyle {
    let background     = Color.white
    let border         = Color.gray.opacity(0.3)
    let cornerRadius: CGFloat = 8
    let font           = Font.system(size: 11, weight: .semibold)
    let horizontalPadding: CGFloat = 8
    let verticalPadding: CGFloat   = 4
}
```

Bubble behavior:
- appears above the cat
- pop-in animation on appear
- auto-dismiss after `AppSettings.bubbleDismissSeconds` (default: 3.0 seconds)
- small downward triangle pointer at bottom center

---

## 7. Cat animation spec

Animation must be subtle and state-driven. Do not build a continuous game loop; use targeted timers and animations only.

### 7.1 Idle

- eye state: `.open`, random blink every `AppSettings.blinkIntervalRange` seconds (default: 3-7 s)
- blink duration: `AppSettings.blinkDurationMs` (default: 120 ms)
- tail: gentle sine sway, amplitude `AppSettings.tailAmplitudeIdle` (default: 1.5 logical px)
- no continuous bounce

### 7.2 Focus

- eye state: `.open` (alert)
- tail: reduced sway, amplitude `AppSettings.tailAmplitudeFocus` (default: 0.5 logical px)
- warm gold aura visible (see Section 8)
- bubble: `Focus 50` or `Focus 25` on session start, auto-dismissed

### 7.3 Break

- eye state: `.sleep` or half-closed
- tail: slightly looser sway, amplitude `AppSettings.tailAmplitudeBreak` (default: 2.0 logical px)
- cool mint aura visible (see Section 8)

### 7.4 Done

- brief stronger glow, one small bounce animation
- bubble: `Ready?` (optional)
- eye state: `.open`

### 7.5 Paused

- eye state: `.closed`
- tail: nearly static, amplitude ~0
- dimmed appearance
- optional bubble: `Paused`

---

## 8. Focus visuals

### Focus
- warm gold aura / glow behind cat
- color: approximately `#FFD580` at 40% opacity
- slightly raised / tighter posture
- milestone spark effects at `AppSettings.milestonePercents` (default: `[25, 50, 75]`)

### Break
- cool mint aura / glow
- color: approximately `#80FFD5` at 35% opacity
- softer / lower posture

### Done
- brief stronger glow, one bounce
- aura color: `#FFD580` at 70% opacity for ~1.5 s, then returns to idle

---

## 9. Timer feature spec

### 9.1 Presets

Presets are loaded from `AppSettings.presets`. Default values:

| Preset key | Focus (sec) | Break (sec) | Bubble text |
|---|---:|---:|---|
| `50_10` | 3000 | 600 | `Focus 50` |
| `25_5` | 1500 | 300 | `Focus 25` |

### 9.2 Timer states

```swift
enum PomodoroMode: String, Codable {
    case idle
    case focus
    case shortBreak
    case done
    case paused
}
```

### 9.3 State transitions

| From | To | Trigger |
|---|---|---|
| idle | focus | user starts session |
| focus | shortBreak | timer reaches zero (automatic) |
| shortBreak | done | timer reaches zero (automatic) |
| paused | focus or shortBreak | user resumes |
| any running | idle | user stops |
| done | focus | user starts next session |

### 9.4 Controls

Idle: Start Focus

Focus: Pause / Stop / `+10 min`

Break: Pause / Stop / `+5 min` / Skip Break

Done: Start Next Focus / Dismiss

### 9.5 In-memory session count

`PomodoroTimerViewModel` holds a single `@Published var completedSessionsToday: Int = 0`. Increment it each time a focus session completes. This value is not persisted; it resets to 0 on app launch.

---

## 10. Bubble and notification behavior

### 10.1 Focus bubble
- text: `Focus 50` or `Focus 25` (from preset config)
- appears near/above cat on session start
- auto-dismissed after `AppSettings.bubbleDismissSeconds`

### 10.2 Break notification
- delivery: Windows desktop notification
- title: `AppSettings.Notifications.breakTitle` (default: `"Break time"`)
- body: `AppSettings.Notifications.breakBody` (default: `"Focus session complete. Time for a break."`)

### 10.3 Break-end notification
- delivery: Windows desktop notification
- title: `AppSettings.Notifications.breakEndTitle` (default: `"Ready?"`)
- body: `AppSettings.Notifications.breakEndBody` (default: `"Break finished. Ready for the next focus session?"`)

---

## 11. UI components

### 11.1 System tray icon
Compact and visually clean. Shows the cat icon and may optionally show remaining time in a framework-appropriate way when the timer is active.

### 11.2 Tray popup
Primary control surface. Contains:
- cat preview
- timer status text
- countdown readout
- progress indicator
- preset selector
- action buttons (Section 9.4)
- today's completed session count (in-memory)

### 11.3 Desktop launchpad
Optional floating compact control surface. Contains:
- cat
- current timer
- controls
- preset selection

### 11.4 Desktop widget
Small always-on-top widget cat positioned on the desktop.

Requirements:
- position persisted in `AppSettings.widgetPosition`
- user-draggable to reposition
- stays visually light (no heavy framed window chrome)
- independent from tray popup
- does not roam freely
- defaults to a safe visible position near a screen edge or taskbar vicinity
- supports multi-monitor safe placement and clamps back into a visible working area if the saved position is no longer valid

---

## 12. Rendering implementation requirements

Do not construct the cat from a tree of rectangle widgets.

Required approach:
- load `REF_ORANGE` (Section 6.2) at app startup
- apply `remapOrange()` (Section 6.3) once per palette to produce the final color grid; cache result
- render to a low-level drawing API in a single draw pass per frame
- redraw only when visual key `(eyeState, tailOffset, emotion, flipX)` changes
- apply eye overrides per Section 6.4
- apply tail offset per Section 6.5

---

## 13. Suggested types

```swift
enum PomodoroMode: String, Codable {
    case idle, focus, shortBreak, done, paused
}

enum PomodoroPreset: String, Codable, CaseIterable {
    case fiftyTen       = "50_10"
    case twentyFiveFive = "25_5"
}

enum EyeState {
    case open, closed, sleep
}

enum CatEmotion {
    case idle, focus, breakTime, done, paused
}

struct CatPalette: Codable {
    var outline: String = "#3e2810"
    var shadow:  String = "#a04000"
    var body:    String = "#dd8c30"
    var light:   String = "#f0b060"
    var vlight:  String = "#ffe8d0"
    var nose:    String = "#e08070"
}
```

Note: `TimerSnapshot` and `TimerDataModels` from the full spec are not needed in this edition.

---

## 14. AppSettings specification

All configurable values are consolidated in `AppSettings`, persisted to local app settings storage such as `UserDefaults`, a preferences file, or an equivalent Windows-appropriate settings mechanism.

```swift
struct AppSettings: Codable {

    // MARK: Cat rendering
    var catPixelScale: Int = 2
    var palette: CatPalette = CatPalette()

    // MARK: Animation timings
    var blinkIntervalMin:   Double = 3.0
    var blinkIntervalMax:   Double = 7.0
    var blinkDurationMs:    Double = 120.0

    var tailAmplitudeIdle:  Double = 1.5
    var tailAmplitudeFocus: Double = 0.5
    var tailAmplitudeBreak: Double = 2.0

    var bubbleDismissSeconds: Double = 3.0

    // MARK: Timer presets
    struct PresetConfig: Codable {
        var focusSec:   Int
        var breakSec:   Int
        var bubbleText: String
    }
    var presets: [String: PresetConfig] = [
        "50_10": PresetConfig(focusSec: 3000, breakSec: 600, bubbleText: "Focus 50"),
        "25_5":  PresetConfig(focusSec: 1500, breakSec: 300, bubbleText: "Focus 25"),
    ]

    // MARK: Milestone sparks
    var milestonePercents: [Int] = [25, 50, 75]

    // MARK: Notifications
    struct Notifications: Codable {
        var breakTitle:    String = "Break time"
        var breakBody:     String = "Focus session complete. Time for a break."
        var breakEndTitle: String = "Ready?"
        var breakEndBody:  String = "Break finished. Ready for the next focus session?"
    }
    var notifications: Notifications = Notifications()

    // MARK: Desktop widget
    var widgetPosition: CGPoint = CGPoint(x: 100, y: 100)
}
```

### AppSettings persistence

```swift
func loadSettings() -> AppSettings {
    guard let data = UserDefaults.standard.data(forKey: "AppSettings"),
          let settings = try? JSONDecoder().decode(AppSettings.self, from: data)
    else { return AppSettings() }
    return settings
}

func saveSettings(_ settings: AppSettings) {
    if let data = try? JSONEncoder().encode(settings) {
        UserDefaults.standard.set(data, forKey: "AppSettings")
    }
}
```

If the implementation is not Swift-based, use an equivalent local settings mechanism while preserving the same data model and behavior.

---

## 15. Acceptance criteria

The implementation is complete only if all of the following are true:

1. The cat visually matches the embedded orange tabby pixel grid in Section 6.
2. The app supports preset-based focus/break timing with two presets (`50/10`, `25/5`).
3. Starting focus shows the temporary focus bubble.
4. Focus completion triggers the break notification.
5. Break completion triggers the break-end notification and transitions to `done` state.
6. Completed focus sessions are counted in memory and displayed in the tray popup or equivalent primary control surface; the count resets on app quit.
7. The cat never becomes a free-roaming desktop pet.
8. System tray UI, tray popup, desktop widget, and launchpad remain visually consistent.
9. All configurable values are read from `AppSettings`, not hardcoded.
10. No SQLite database, no CSV export, and no session history are written anywhere.
11. The desktop widget can be repositioned by the user and restored to a visible screen location on relaunch.
12. The app remains usable on standard desktop monitors without any notch-specific layout assumptions.

---

## 16. Final short developer brief

Build a Windows desktop Pomodoro companion app with one orange pixel tabby cat. The complete 16x20 pixel grid is in Section 6.2; apply the orange palette remapping function in Section 6.3 at startup and cache the result. Eye overrides (Section 6.4) and tail offset (Section 6.5) drive per-frame rendering into a low-level drawing context. Support `50/10` and `25/5` presets (configured via `AppSettings`), show `Focus 50` / `Focus 25` bubbles on session start, and send Windows desktop notifications when focus ends and when break ends. Track completed sessions as an in-memory counter only: no database, no export, no persistence beyond the current run. All timings, palette values, notification copy, and widget position are read from `AppSettings`; nothing is hardcoded.
