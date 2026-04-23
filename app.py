from __future__ import annotations

import ctypes
import json
import math
import random
import time
import tkinter as tk
from ctypes import wintypes
from dataclasses import asdict, dataclass, field
from enum import Enum
from pathlib import Path
from tkinter import ttk
from typing import Callable


USER32 = ctypes.windll.user32
SHELL32 = ctypes.windll.shell32
KERNEL32 = ctypes.windll.kernel32

WM_DESTROY = 0x0002
WM_COMMAND = 0x0111
WM_APP = 0x8000
WM_LBUTTONUP = 0x0202
WM_RBUTTONUP = 0x0205
NIM_ADD = 0x00000000
NIM_MODIFY = 0x00000001
NIM_DELETE = 0x00000002
NIF_MESSAGE = 0x00000001
NIF_ICON = 0x00000002
NIF_TIP = 0x00000004
NIF_INFO = 0x00000010
IMAGE_ICON = 1
LR_DEFAULTSIZE = 0x00000040
LR_SHARED = 0x00008000
CW_USEDEFAULT = -2147483648
CS_HREDRAW = 0x0002
CS_VREDRAW = 0x0001
WS_OVERLAPPED = 0x00000000
WS_SYSMENU = 0x00080000
PM_REMOVE = 0x0001
TPM_RIGHTBUTTON = 0x0002
TPM_RETURNCMD = 0x0100
MF_STRING = 0x00000000
MF_SEPARATOR = 0x00000800
NIIF_INFO = 0x00000001
TRAY_CALLBACK_MSG = WM_APP + 1
TRAY_SHOW_ID = 1001
TRAY_QUIT_ID = 1002
LRESULT = getattr(wintypes, "LRESULT", ctypes.c_ssize_t)


def make_int_resource(value: int):
    return ctypes.cast(ctypes.c_void_p(value), wintypes.LPCWSTR)


USER32.DefWindowProcW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
USER32.DefWindowProcW.restype = LRESULT


class PomodoroMode(str, Enum):
    IDLE = "idle"
    FOCUS = "focus"
    SHORT_BREAK = "shortBreak"
    DONE = "done"
    PAUSED = "paused"


class EyeState(str, Enum):
    OPEN = "open"
    CLOSED = "closed"
    SLEEP = "sleep"


class CatEmotion(str, Enum):
    IDLE = "idle"
    FOCUS = "focus"
    BREAK_TIME = "breakTime"
    DONE = "done"
    PAUSED = "paused"


@dataclass
class CatPalette:
    outline: str = "#3e2810"
    shadow: str = "#a04000"
    body: str = "#dd8c30"
    light: str = "#f0b060"
    vlight: str = "#ffe8d0"
    nose: str = "#e08070"


@dataclass
class PresetConfig:
    focusSec: int
    breakSec: int
    bubbleText: str


@dataclass
class Notifications:
    breakTitle: str = "Break time"
    breakBody: str = "Focus session complete. Time for a break."
    breakEndTitle: str = "Ready?"
    breakEndBody: str = "Break finished. Ready for the next focus session?"


@dataclass
class AppSettings:
    catPixelScale: int = 3
    palette: CatPalette = field(default_factory=CatPalette)
    blinkIntervalMin: float = 3.0
    blinkIntervalMax: float = 7.0
    blinkDurationMs: float = 120.0
    tailAmplitudeIdle: float = 1.5
    tailAmplitudeFocus: float = 0.5
    tailAmplitudeBreak: float = 2.0
    bubbleDismissSeconds: float = 3.0
    presets: dict[str, PresetConfig] = field(
        default_factory=lambda: {
            "50_10": PresetConfig(focusSec=3000, breakSec=600, bubbleText="Focus 50"),
            "25_5": PresetConfig(focusSec=1500, breakSec=300, bubbleText="Focus 25"),
        }
    )
    milestonePercents: list[int] = field(default_factory=lambda: [25, 50, 75])
    notifications: Notifications = field(default_factory=Notifications)
    widgetPosition: dict[str, int] = field(default_factory=lambda: {"x": 100, "y": 100})

    @staticmethod
    def from_dict(raw: dict) -> "AppSettings":
        palette = CatPalette(**raw.get("palette", {}))
        notifications = Notifications(**raw.get("notifications", {}))
        presets = {
            key: PresetConfig(**value) for key, value in raw.get("presets", {}).items()
        } or {
            "50_10": PresetConfig(focusSec=3000, breakSec=600, bubbleText="Focus 50"),
            "25_5": PresetConfig(focusSec=1500, breakSec=300, bubbleText="Focus 25"),
        }
        return AppSettings(
            catPixelScale=raw.get("catPixelScale", 3),
            palette=palette,
            blinkIntervalMin=raw.get("blinkIntervalMin", 3.0),
            blinkIntervalMax=raw.get("blinkIntervalMax", 7.0),
            blinkDurationMs=raw.get("blinkDurationMs", 120.0),
            tailAmplitudeIdle=raw.get("tailAmplitudeIdle", 1.5),
            tailAmplitudeFocus=raw.get("tailAmplitudeFocus", 0.5),
            tailAmplitudeBreak=raw.get("tailAmplitudeBreak", 2.0),
            bubbleDismissSeconds=raw.get("bubbleDismissSeconds", 3.0),
            presets=presets,
            milestonePercents=raw.get("milestonePercents", [25, 50, 75]),
            notifications=notifications,
            widgetPosition=raw.get("widgetPosition", {"x": 100, "y": 100}),
        )

    def to_dict(self) -> dict:
        data = asdict(self)
        data["palette"] = asdict(self.palette)
        data["notifications"] = asdict(self.notifications)
        data["presets"] = {key: asdict(value) for key, value in self.presets.items()}
        return data


SETTINGS_PATH = Path(__file__).with_name("app_settings.json")


def load_settings() -> AppSettings:
    if SETTINGS_PATH.exists():
        try:
            return AppSettings.from_dict(json.loads(SETTINGS_PATH.read_text(encoding="utf-8")))
        except (json.JSONDecodeError, OSError, TypeError, ValueError):
            pass
    return AppSettings()


def save_settings(settings: AppSettings) -> None:
    SETTINGS_PATH.write_text(json.dumps(settings.to_dict(), indent=2), encoding="utf-8")


REF_ORANGE: list[list[str | None]] = [
    [None, None, None, None, "#3e3c3d", None, None, None, None, None, None, "#38393b", None, None, None, None],
    [None, None, "#333333", "#4c3a24", "#d09c60", "#3e403b", None, None, None, "#929395", "#4f3e2c", "#d9a363", "#41413f", None, None, None],
    [None, None, "#323433", "#4f3a1f", "#e29d4f", "#a58b72", "#3f3d3e", "#3e3d39", "#3b3b3b", "#70665d", "#b58964", "#dc9d50", "#3e403b", None, None, None],
    [None, None, "#323335", "#52381d", "#e59e46", "#bd8749", "#4b3a20", "#563610", "#4e3f28", "#816840", "#c58641", "#e19d52", "#3e403b", None, None, None],
    [None, None, "#3f372a", "#563a13", "#e39e43", "#e1a042", "#9e622c", "#e2a346", "#9b651d", "#c98d45", "#e49f44", "#e0a048", "#50462b", None, None, None],
    [None, "#3d3f3e", "#cea56d", "#e3a143", "#e6a144", "#eb9d48", "#e09e3e", "#e0a23b", "#e3a045", "#d8a24c", "#e49f42", "#e19c3f", "#e0a046", "#3e3936", None, None],
    [None, "#3d3f3e", "#8b6751", "#9c6628", "#d5a14d", "#403c31", "#eb9f41", "#ea9a41", "#e89d40", "#926c2d", "#4a3a21", "#e69a4c", "#966636", "#3f4038", None, None],
    [None, "#3d3f3c", "#cca564", "#d29f5e", "#ffe1d4", "#e49d4b", "#de9d4b", "#4c4034", "#daa36a", "#dea148", "#d4a066", "#ffe5d7", "#e49d45", "#3b393e", None, None],
    [None, "#3d3f3c", "#8f6a3d", "#9a661d", "#d5a261", "#e59f49", "#463a24", "#d4a66b", "#524116", "#997038", "#e09e4a", "#d7a05f", "#a1622d", "#3c413b", None, None],
    [None, "#969497", "#55493b", "#73541d", "#e39c40", "#e1a046", "#936335", "#d7a246", "#9a6726", "#b37a37", "#e1a046", "#e0a049", "#745739", "#979589", None, None],
    [None, None, "#42382c", "#5a3b0f", "#e39d3e", "#e59e44", "#e4a03d", "#e59e44", "#e59e44", "#e49f42", "#e29f46", "#e0a049", "#47391f", None, None, None],
    [None, "#3b382f", "#b79361", "#c7883b", "#e49f44", "#e59e42", "#e49f44", "#e49f42", "#e29f44", "#e29f46", "#e29f44", "#e1a046", "#c08340", "#443b32", None, None],
    ["#3d3d3d", "#b68d57", "#dc9e47", "#e5a045", "#e3a045", "#e3a045", "#e29f44", "#e2a042", "#e29f44", "#e29f46", "#e29f44", "#e29f48", "#8a643f", "#c2883e", "#4a3a2b", None],
    ["#383c3b", "#d9a051", "#e49e46", "#e79d44", "#e49f42", "#e49e48", "#e79b43", "#e2a147", "#e79c49", "#e6a144", "#e39e43", "#dfa03f", "#e69f45", "#8b653e", "#423934", None],
    ["#3d3e40", "#d39e50", "#e4a244", "#e2a042", "#e1a044", "#e09f4b", "#453e38", "#503b38", "#493a33", "#947244", "#e29f46", "#df9f48", "#895d2e", "#bc8a4b", "#49402f", None],
    [None, "#50412a", "#d5a35e", "#dca34a", "#e2a145", "#c18d3a", "#b68b5e", "#3e413a", "#ac9470", "#b78c55", "#c58b37", "#c38b3e", "#bc8b51", "#4c3726", "#796042", "#3d3329"],
    [None, "#33342f", "#c7b287", "#cea965", "#cea669", "#b79565", "#b59763", "#443e3e", "#ab9475", "#b29365", "#b3955f", "#b29364", "#b79160", "#42332c", "#7f562a", "#4b3923"],
    [None, None, "#393939", "#424041", "#40423f", "#41413f", "#3a3c39", "#4a4235", "#47362f", "#4f4335", "#473d34", "#483e34", "#443c39", "#83592f", "#ad7a45", "#4d402f"],
    [None, None, None, None, None, None, "#373d3d", "#8f633e", "#dc9f4c", "#b77c2e", "#a16421", "#e4a34f", "#875b34", "#c38f44", "#3f3533", None],
    [None, None, None, None, None, None, None, "#3c3e3b", "#403e3f", "#3f403b", "#403f3d", "#403f3d", "#3e403d", "#423e3f", None, None],
]


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    value = hex_color.lstrip("#")
    return int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16)


def remap_orange(hex_color: str, palette: CatPalette) -> str:
    r, g, b = hex_to_rgb(hex_color)
    is_outline = r < 80 and g < 70 and b < 60
    if is_outline:
        return palette.outline
    is_dark = r < 130 or (float(r) > float(g) * 1.2 and g < 120)
    if is_dark:
        return palette.shadow
    is_light = r > 220 or (g > 180 and b > 150)
    if is_light:
        return palette.vlight
    is_mid = r > 180
    if is_mid:
        return palette.body
    return palette.light


class PixelCatRenderer:
    def __init__(self, palette: CatPalette) -> None:
        self.palette = palette
        self.grid = [
            [remap_orange(color, palette) if color else None for color in row]
            for row in REF_ORANGE
        ]

    def draw(
        self,
        canvas: tk.Canvas,
        origin_x: float,
        origin_y: float,
        pixel_scale: int,
        eye_state: EyeState,
        tail_offset: float,
        emotion: CatEmotion,
        bubble_text: str | None = None,
    ) -> None:
        canvas.delete("all")
        width = pixel_scale * 16
        height = pixel_scale * 20
        if emotion == CatEmotion.FOCUS:
            self._draw_aura(canvas, origin_x, origin_y, width, height, "#ffd580", 3)
        elif emotion == CatEmotion.BREAK_TIME:
            self._draw_aura(canvas, origin_x, origin_y, width, height, "#80ffd5", 2)
        elif emotion == CatEmotion.DONE:
            self._draw_aura(canvas, origin_x, origin_y, width, height, "#ffe4a3", 4)
        elif emotion == CatEmotion.PAUSED:
            self._draw_aura(canvas, origin_x, origin_y, width, height, "#d9d9d9", 1)

        for row_index, row in enumerate(self.grid):
            extra_x = round(tail_offset * (row_index - 14) * 0.3) if row_index >= 15 else 0
            for col_index, color in enumerate(row):
                if color is None:
                    continue
                x1 = origin_x + col_index * pixel_scale + extra_x
                y1 = origin_y + row_index * pixel_scale
                x2 = x1 + pixel_scale
                y2 = y1 + pixel_scale
                fill = color
                if eye_state in {EyeState.CLOSED, EyeState.SLEEP} and row_index == 6 and col_index in {5, 9, 10}:
                    fill = self.palette.body
                if emotion == CatEmotion.PAUSED:
                    fill = self._blend(fill, "#a0a0a0", 0.35)
                canvas.create_rectangle(x1, y1, x2, y2, fill=fill, outline=fill)
                if eye_state in {EyeState.CLOSED, EyeState.SLEEP} and row_index == 6 and col_index in {5, 9, 10}:
                    line_h = 2 if eye_state == EyeState.SLEEP else 1
                    canvas.create_rectangle(
                        x1,
                        y2 - line_h,
                        x2,
                        y2,
                        fill=self.palette.outline,
                        outline=self.palette.outline,
                    )

        if bubble_text:
            self._draw_bubble(canvas, origin_x + width / 2, origin_y - 12, bubble_text)

    def _draw_aura(self, canvas: tk.Canvas, x: float, y: float, width: int, height: int, color: str, steps: int) -> None:
        for step in range(steps, 0, -1):
            pad = 6 * step
            canvas.create_oval(
                x - pad,
                y - pad / 2,
                x + width + pad,
                y + height + pad,
                fill=color,
                outline="",
                stipple="gray50" if step > 1 else "gray25",
            )

    def _draw_bubble(self, canvas: tk.Canvas, center_x: float, bottom_y: float, text: str) -> None:
        text_id = canvas.create_text(center_x, bottom_y - 20, text=text, font=("Segoe UI", 10, "bold"), fill="#3a3128")
        x1, y1, x2, y2 = canvas.bbox(text_id)
        pad_x = 10
        pad_y = 6
        rx1 = x1 - pad_x
        ry1 = y1 - pad_y
        rx2 = x2 + pad_x
        ry2 = y2 + pad_y
        canvas.create_rectangle(rx1, ry1, rx2, ry2, fill="white", outline="#d3cec8", width=1)
        canvas.create_polygon(
            center_x - 6,
            ry2,
            center_x + 6,
            ry2,
            center_x,
            ry2 + 8,
            fill="white",
            outline="#d3cec8",
        )
        canvas.tag_raise(text_id)

    def _blend(self, color_a: str, color_b: str, amount: float) -> str:
        a_r, a_g, a_b = hex_to_rgb(color_a)
        b_r, b_g, b_b = hex_to_rgb(color_b)
        r = int(a_r + (b_r - a_r) * amount)
        g = int(a_g + (b_g - a_g) * amount)
        b = int(a_b + (b_b - a_b) * amount)
        return f"#{r:02x}{g:02x}{b:02x}"


class PomodoroEngine:
    def __init__(self, settings: AppSettings) -> None:
        self.settings = settings
        self.current_preset_key = "25_5"
        self.mode = PomodoroMode.IDLE
        self.previous_mode = PomodoroMode.IDLE
        self.remaining_seconds = self.settings.presets[self.current_preset_key].focusSec
        self.phase_total_seconds = self.remaining_seconds
        self.phase_end_monotonic: float | None = None
        self.completed_sessions_today = 0
        self._fired_milestones: set[int] = set()

    @property
    def current_preset(self) -> PresetConfig:
        return self.settings.presets[self.current_preset_key]

    def set_preset(self, key: str) -> None:
        self.current_preset_key = key
        if self.mode == PomodoroMode.IDLE:
            self.remaining_seconds = self.current_preset.focusSec
            self.phase_total_seconds = self.remaining_seconds

    def start_focus(self, now: float) -> dict:
        self.mode = PomodoroMode.FOCUS
        self.previous_mode = PomodoroMode.FOCUS
        self.remaining_seconds = self.current_preset.focusSec
        self.phase_total_seconds = self.remaining_seconds
        self.phase_end_monotonic = now + self.remaining_seconds
        self._fired_milestones.clear()
        return {"event": "focus_started", "bubble": self.current_preset.bubbleText}

    def pause(self) -> None:
        if self.mode in {PomodoroMode.FOCUS, PomodoroMode.SHORT_BREAK} and self.phase_end_monotonic is not None:
            self.previous_mode = self.mode
            self.remaining_seconds = max(0, math.ceil(self.phase_end_monotonic - time.monotonic()))
            self.mode = PomodoroMode.PAUSED
            self.phase_end_monotonic = None

    def resume(self, now: float) -> None:
        if self.mode == PomodoroMode.PAUSED:
            target_mode = self.previous_mode if self.previous_mode != PomodoroMode.IDLE else PomodoroMode.FOCUS
            self.mode = target_mode
            self.phase_total_seconds = max(self.phase_total_seconds, self.remaining_seconds)
            self.phase_end_monotonic = now + self.remaining_seconds

    def stop(self) -> None:
        self.mode = PomodoroMode.IDLE
        self.previous_mode = PomodoroMode.IDLE
        self.remaining_seconds = self.current_preset.focusSec
        self.phase_total_seconds = self.remaining_seconds
        self.phase_end_monotonic = None
        self._fired_milestones.clear()

    def add_time(self, seconds: int) -> None:
        if self.mode in {PomodoroMode.FOCUS, PomodoroMode.SHORT_BREAK, PomodoroMode.PAUSED}:
            self.remaining_seconds += seconds
            self.phase_total_seconds += seconds
            if self.phase_end_monotonic is not None:
                self.phase_end_monotonic += seconds

    def skip_break(self) -> None:
        if self.mode == PomodoroMode.SHORT_BREAK:
            self.mode = PomodoroMode.DONE
            self.remaining_seconds = 0
            self.phase_end_monotonic = None

    def tick(self, now: float) -> list[dict]:
        events: list[dict] = []
        if self.mode not in {PomodoroMode.FOCUS, PomodoroMode.SHORT_BREAK} or self.phase_end_monotonic is None:
            return events

        seconds_left = max(0, math.ceil(self.phase_end_monotonic - now))
        self.remaining_seconds = seconds_left

        if self.mode == PomodoroMode.FOCUS:
            elapsed = self.phase_total_seconds - seconds_left
            if self.phase_total_seconds > 0:
                percent = int((elapsed / self.phase_total_seconds) * 100)
                for milestone in self.settings.milestonePercents:
                    if percent >= milestone and milestone not in self._fired_milestones:
                        self._fired_milestones.add(milestone)
                        events.append({"event": "milestone", "percent": milestone})

        if seconds_left > 0:
            return events

        if self.mode == PomodoroMode.FOCUS:
            self.completed_sessions_today += 1
            self.mode = PomodoroMode.SHORT_BREAK
            self.previous_mode = PomodoroMode.SHORT_BREAK
            self.remaining_seconds = self.current_preset.breakSec
            self.phase_total_seconds = self.current_preset.breakSec
            self.phase_end_monotonic = now + self.remaining_seconds
            self._fired_milestones.clear()
            events.append({"event": "break_started"})
        elif self.mode == PomodoroMode.SHORT_BREAK:
            self.mode = PomodoroMode.DONE
            self.previous_mode = PomodoroMode.DONE
            self.phase_end_monotonic = None
            self.remaining_seconds = 0
            events.append({"event": "break_ended"})

        return events

    def progress(self) -> float:
        if self.mode in {PomodoroMode.IDLE, PomodoroMode.DONE}:
            return 0.0
        if self.phase_total_seconds <= 0:
            return 0.0
        return min(1.0, max(0.0, 1.0 - (self.remaining_seconds / self.phase_total_seconds)))


class NotificationManager:
    def __init__(self, tray_icon: "TrayIcon | None") -> None:
        self.tray_icon = tray_icon

    def notify(self, title: str, body: str) -> None:
        if self.tray_icon is not None:
            self.tray_icon.show_balloon(title, body)


WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)


class WNDCLASS(ctypes.Structure):
    _fields_ = [
        ("style", wintypes.UINT),
        ("lpfnWndProc", WNDPROC),
        ("cbClsExtra", ctypes.c_int),
        ("cbWndExtra", ctypes.c_int),
        ("hInstance", wintypes.HINSTANCE),
        ("hIcon", wintypes.HICON),
        ("hCursor", wintypes.HANDLE),
        ("hbrBackground", wintypes.HBRUSH),
        ("lpszMenuName", wintypes.LPCWSTR),
        ("lpszClassName", wintypes.LPCWSTR),
    ]


class POINT(ctypes.Structure):
    _fields_ = [("x", wintypes.LONG), ("y", wintypes.LONG)]


class MSG(ctypes.Structure):
    _fields_ = [
        ("hwnd", wintypes.HWND),
        ("message", wintypes.UINT),
        ("wParam", wintypes.WPARAM),
        ("lParam", wintypes.LPARAM),
        ("time", wintypes.DWORD),
        ("pt", POINT),
        ("lPrivate", wintypes.DWORD),
    ]


class NOTIFYICONDATAW(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("hWnd", wintypes.HWND),
        ("uID", wintypes.UINT),
        ("uFlags", wintypes.UINT),
        ("uCallbackMessage", wintypes.UINT),
        ("hIcon", wintypes.HICON),
        ("szTip", wintypes.WCHAR * 128),
        ("dwState", wintypes.DWORD),
        ("dwStateMask", wintypes.DWORD),
        ("szInfo", wintypes.WCHAR * 256),
        ("uTimeoutOrVersion", wintypes.UINT),
        ("szInfoTitle", wintypes.WCHAR * 64),
        ("dwInfoFlags", wintypes.DWORD),
        ("guidItem", ctypes.c_byte * 16),
        ("hBalloonIcon", wintypes.HICON),
    ]


class TrayIcon:
    def __init__(self, on_toggle: Callable[[], None], on_quit: Callable[[], None]) -> None:
        self.on_toggle = on_toggle
        self.on_quit = on_quit
        self.hwnd: int | None = None
        self.wndproc_ref = WNDPROC(self._wndproc)
        self.class_name = f"NotchCatPomodoroTray-{id(self)}"
        self._register_window()
        self._create_icon()

    def _register_window(self) -> None:
        h_instance = KERNEL32.GetModuleHandleW(None)
        wc = WNDCLASS()
        wc.style = CS_HREDRAW | CS_VREDRAW
        wc.lpfnWndProc = self.wndproc_ref
        wc.hInstance = h_instance
        wc.hIcon = USER32.LoadIconW(None, make_int_resource(32512))
        wc.lpszClassName = self.class_name
        USER32.RegisterClassW(ctypes.byref(wc))
        hwnd = USER32.CreateWindowExW(
            0,
            self.class_name,
            self.class_name,
            WS_OVERLAPPED | WS_SYSMENU,
            CW_USEDEFAULT,
            CW_USEDEFAULT,
            0,
            0,
            None,
            None,
            h_instance,
            None,
        )
        self.hwnd = hwnd

    def _create_icon(self) -> None:
        if self.hwnd is None:
            return
        nid = NOTIFYICONDATAW()
        nid.cbSize = ctypes.sizeof(NOTIFYICONDATAW)
        nid.hWnd = self.hwnd
        nid.uID = 1
        nid.uFlags = NIF_MESSAGE | NIF_ICON | NIF_TIP
        nid.uCallbackMessage = TRAY_CALLBACK_MSG
        nid.hIcon = USER32.LoadImageW(None, make_int_resource(32512), IMAGE_ICON, 0, 0, LR_DEFAULTSIZE | LR_SHARED)
        nid.szTip = "Notch Cat Pomodoro"
        SHELL32.Shell_NotifyIconW(NIM_ADD, ctypes.byref(nid))

    def show_balloon(self, title: str, message: str) -> None:
        if self.hwnd is None:
            return
        nid = NOTIFYICONDATAW()
        nid.cbSize = ctypes.sizeof(NOTIFYICONDATAW)
        nid.hWnd = self.hwnd
        nid.uID = 1
        nid.uFlags = NIF_INFO
        nid.dwInfoFlags = NIIF_INFO
        nid.szInfoTitle = title[:63]
        nid.szInfo = message[:255]
        SHELL32.Shell_NotifyIconW(NIM_MODIFY, ctypes.byref(nid))

    def destroy(self) -> None:
        if self.hwnd is None:
            return
        nid = NOTIFYICONDATAW()
        nid.cbSize = ctypes.sizeof(NOTIFYICONDATAW)
        nid.hWnd = self.hwnd
        nid.uID = 1
        SHELL32.Shell_NotifyIconW(NIM_DELETE, ctypes.byref(nid))
        USER32.DestroyWindow(self.hwnd)
        self.hwnd = None

    def _show_menu(self) -> None:
        menu = USER32.CreatePopupMenu()
        USER32.AppendMenuW(menu, MF_STRING, TRAY_SHOW_ID, "Open controls")
        USER32.AppendMenuW(menu, MF_SEPARATOR, 0, None)
        USER32.AppendMenuW(menu, MF_STRING, TRAY_QUIT_ID, "Quit")
        point = POINT()
        USER32.GetCursorPos(ctypes.byref(point))
        USER32.SetForegroundWindow(self.hwnd)
        command = USER32.TrackPopupMenu(
            menu, TPM_RIGHTBUTTON | TPM_RETURNCMD, point.x, point.y, 0, self.hwnd, None
        )
        USER32.DestroyMenu(menu)
        if command == TRAY_SHOW_ID:
            self.on_toggle()
        elif command == TRAY_QUIT_ID:
            self.on_quit()

    def _wndproc(self, hwnd, msg, w_param, l_param):
        if msg == TRAY_CALLBACK_MSG:
            if l_param == WM_LBUTTONUP:
                self.on_toggle()
            elif l_param == WM_RBUTTONUP:
                self._show_menu()
            return 0
        if msg == WM_COMMAND:
            command = w_param & 0xFFFF
            if command == TRAY_SHOW_ID:
                self.on_toggle()
            elif command == TRAY_QUIT_ID:
                self.on_quit()
            return 0
        if msg == WM_DESTROY:
            USER32.PostQuitMessage(0)
            return 0
        safe_w_param = wintypes.WPARAM(w_param)
        safe_l_param = wintypes.LPARAM(ctypes.c_ssize_t(l_param).value)
        return USER32.DefWindowProcW(hwnd, msg, safe_w_param, safe_l_param)


class NotchCatPomodoroApp:
    def __init__(self) -> None:
        self.settings = load_settings()
        self.engine = PomodoroEngine(self.settings)
        self.root = tk.Tk()
        self.root.withdraw()
        self.root.title("Notch Cat Pomodoro")
        self.renderer = PixelCatRenderer(self.settings.palette)
        self.bubble_text: str | None = None
        self.bubble_until = 0.0
        self.blink_until = 0.0
        self.next_blink_at = time.monotonic() + random.uniform(
            self.settings.blinkIntervalMin, self.settings.blinkIntervalMax
        )
        self.animation_phase = 0.0
        self._is_quitting = False
        self._tick_after_id: str | None = None
        self.tray_icon = TrayIcon(self.show_control_window, self.quit)
        self.notifications = NotificationManager(self.tray_icon)
        self._build_widget_window()
        self._build_control_window()
        self._tick_after_id = self.root.after(100, self._tick)

    def _build_widget_window(self) -> None:
        self.widget_window = tk.Toplevel(self.root)
        self.widget_window.title("Notch Cat Widget")
        self.widget_window.attributes("-topmost", True)
        self.widget_window.configure(bg="#f7f0e8")
        self.widget_window.resizable(False, False)
        self.widget_window.protocol("WM_DELETE_WINDOW", self.widget_window.withdraw)
        pos = self._clamp_widget_position(
            int(self.settings.widgetPosition.get("x", 100)),
            int(self.settings.widgetPosition.get("y", 100)),
            190,
            190,
        )
        self.widget_window.geometry(f"190x190+{pos[0]}+{pos[1]}")
        self.widget_canvas = tk.Canvas(
            self.widget_window,
            width=190,
            height=190,
            bg="#f7f0e8",
            highlightthickness=1,
            highlightbackground="#eadfce",
            bd=0,
        )
        self.widget_canvas.pack(fill="both", expand=True)
        self._install_drag_bindings(self.widget_window)
        self._install_drag_bindings(self.widget_canvas)

    def _build_control_window(self) -> None:
        self.control_window = tk.Toplevel(self.root)
        self.control_window.title("Notch Cat Pomodoro Controls")
        self.control_window.configure(bg="#fffaf4")
        self.control_window.geometry("420x255+320+180")
        self.control_window.minsize(420, 255)
        self.control_window.protocol("WM_DELETE_WINDOW", self.control_window.withdraw)

        style = ttk.Style(self.control_window)
        style.theme_use("clam")
        style.configure("TFrame", background="#fffaf4")
        style.configure("TLabel", background="#fffaf4", foreground="#3b2d1f")
        style.configure("Header.TLabel", font=("Segoe UI Semibold", 16))
        style.configure("Body.TLabel", font=("Segoe UI", 10))
        style.configure("Accent.TButton", font=("Segoe UI Semibold", 10))
        style.configure("Time.TLabel", font=("Segoe UI Semibold", 20), background="#fffaf4", foreground="#2f2419")

        outer = ttk.Frame(self.control_window, padding=14)
        outer.pack(fill="both", expand=True)

        top = ttk.Frame(outer)
        top.pack(fill="x", pady=(0, 12))
        top.columnconfigure(0, weight=1)
        top.columnconfigure(1, weight=1)

        left = ttk.Frame(top)
        left.grid(row=0, column=0, sticky="nw")
        self.status_var = tk.StringVar(value="Idle")
        self.time_var = tk.StringVar(value=self._format_time(self.engine.remaining_seconds))
        self.sessions_var = tk.StringVar(value="Completed today: 0")
        ttk.Label(left, text="Current status", style="Body.TLabel").pack(anchor="w")
        ttk.Label(left, textvariable=self.status_var, style="Header.TLabel").pack(anchor="w", pady=(2, 10))
        ttk.Label(left, text="Remaining time", style="Body.TLabel").pack(anchor="w")
        ttk.Label(left, textvariable=self.time_var, style="Time.TLabel").pack(anchor="w", pady=(2, 0))

        right = ttk.Frame(top)
        right.grid(row=0, column=1, sticky="ne")
        self.preset_var = tk.StringVar(value=self.engine.current_preset_key)
        ttk.Label(right, text="Preset", style="Body.TLabel").pack(anchor="w")
        preset_buttons = ttk.Frame(right)
        preset_buttons.pack(anchor="w", pady=(4, 10))
        ttk.Radiobutton(
            preset_buttons,
            text="25 / 5",
            value="25_5",
            variable=self.preset_var,
            command=self._on_preset_change,
        ).pack(anchor="w")
        ttk.Radiobutton(
            preset_buttons,
            text="50 / 10",
            value="50_10",
            variable=self.preset_var,
            command=self._on_preset_change,
        ).pack(anchor="w")
        ttk.Label(right, textvariable=self.sessions_var, style="Body.TLabel").pack(anchor="w")

        self.progress = ttk.Progressbar(outer, length=360, mode="determinate", maximum=100)
        self.progress.pack(fill="x", pady=(0, 10))

        buttons = ttk.Frame(outer)
        buttons.pack(fill="x")
        self.start_button = ttk.Button(buttons, text="Start Focus", style="Accent.TButton", command=self._start_focus)
        self.pause_button = ttk.Button(buttons, text="Pause", command=self._pause_resume)
        self.stop_button = ttk.Button(buttons, text="Stop", command=self._stop)
        self.extra_button = ttk.Button(buttons, text="+10 min", command=self._add_time)
        self.skip_button = ttk.Button(buttons, text="Skip Break", command=self._skip_break)
        self.start_button.grid(row=0, column=0, padx=(0, 8), pady=4, sticky="ew")
        self.pause_button.grid(row=0, column=1, padx=(0, 8), pady=4, sticky="ew")
        self.stop_button.grid(row=0, column=2, pady=4, sticky="ew")
        self.extra_button.grid(row=1, column=0, padx=(0, 8), pady=4, sticky="ew")
        self.skip_button.grid(row=1, column=1, padx=(0, 8), pady=4, sticky="ew")
        for index in range(3):
            buttons.columnconfigure(index, weight=1)
        self._refresh_ui()

    def _start_drag(self, event: tk.Event) -> None:
        self._drag_offset_x = event.x_root - self.widget_window.winfo_x()
        self._drag_offset_y = event.y_root - self.widget_window.winfo_y()

    def _on_drag(self, event: tk.Event) -> None:
        x = event.x_root - self._drag_offset_x
        y = event.y_root - self._drag_offset_y
        x, y = self._clamp_widget_position(x, y, 190, 190)
        self.widget_window.geometry(f"+{x}+{y}")
        self.settings.widgetPosition = {"x": x, "y": y}
        save_settings(self.settings)

    def _install_drag_bindings(self, widget) -> None:
        widget.bind("<ButtonPress-1>", self._start_drag)
        widget.bind("<B1-Motion>", self._on_drag)

    def _clamp_widget_position(self, x: int, y: int, width: int | None = None, height: int | None = None) -> tuple[int, int]:
        self.root.update_idletasks()
        width = width or 190
        height = height or 190
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        return (
            max(0, min(x, screen_w - width)),
            max(0, min(y, screen_h - height - 40)),
        )

    def _on_preset_change(self) -> None:
        self.engine.set_preset(self.preset_var.get())
        self._refresh_ui()

    def _start_focus(self) -> None:
        event = self.engine.start_focus(time.monotonic())
        self._show_bubble(event.get("bubble"))
        self._refresh_ui()

    def _pause_resume(self) -> None:
        if self.engine.mode == PomodoroMode.PAUSED:
            self.engine.resume(time.monotonic())
        else:
            self.engine.pause()
        self._refresh_ui()

    def _stop(self) -> None:
        self.engine.stop()
        self._refresh_ui()

    def _add_time(self) -> None:
        if self.engine.mode == PomodoroMode.SHORT_BREAK:
            self.engine.add_time(300)
        else:
            self.engine.add_time(600)
        self._refresh_ui()

    def _skip_break(self) -> None:
        self.engine.skip_break()
        self._refresh_ui()

    def show_control_window(self) -> None:
        if self.control_window.state() == "withdrawn":
            self.control_window.deiconify()
        self.control_window.lift()
        self.control_window.focus_force()
        self.control_window.attributes("-topmost", True)

    def _show_bubble(self, text: str | None) -> None:
        if not text:
            return
        self.bubble_text = text
        self.bubble_until = time.monotonic() + self.settings.bubbleDismissSeconds

    def _tick(self) -> None:
        if self._is_quitting or not self.root.winfo_exists():
            return
        self._drain_windows_messages()
        now = time.monotonic()
        self.animation_phase += 0.25
        if now >= self.next_blink_at:
            self.blink_until = now + (self.settings.blinkDurationMs / 1000.0)
            self.next_blink_at = now + random.uniform(
                self.settings.blinkIntervalMin, self.settings.blinkIntervalMax
            )

        for event in self.engine.tick(now):
            if event["event"] == "break_started":
                self.notifications.notify(
                    self.settings.notifications.breakTitle,
                    self.settings.notifications.breakBody,
                )
                self._show_bubble("Break")
            elif event["event"] == "break_ended":
                self.notifications.notify(
                    self.settings.notifications.breakEndTitle,
                    self.settings.notifications.breakEndBody,
                )
                self._show_bubble("Ready?")
            elif event["event"] == "milestone":
                self._show_bubble(f"{event['percent']}%")

        if self.bubble_text and now > self.bubble_until:
            self.bubble_text = None

        self._render_widget()
        self._refresh_ui()
        self._tick_after_id = self.root.after(100, self._tick)

    def _render_widget(self) -> None:
        mode = self.engine.mode
        emotion = {
            PomodoroMode.IDLE: CatEmotion.IDLE,
            PomodoroMode.FOCUS: CatEmotion.FOCUS,
            PomodoroMode.SHORT_BREAK: CatEmotion.BREAK_TIME,
            PomodoroMode.DONE: CatEmotion.DONE,
            PomodoroMode.PAUSED: CatEmotion.PAUSED,
        }[mode]
        if mode == PomodoroMode.SHORT_BREAK:
            eye_state = EyeState.SLEEP
        elif mode == PomodoroMode.PAUSED:
            eye_state = EyeState.CLOSED
        elif time.monotonic() < self.blink_until:
            eye_state = EyeState.CLOSED
        else:
            eye_state = EyeState.OPEN

        amplitude = {
            CatEmotion.IDLE: self.settings.tailAmplitudeIdle,
            CatEmotion.FOCUS: self.settings.tailAmplitudeFocus,
            CatEmotion.BREAK_TIME: self.settings.tailAmplitudeBreak,
            CatEmotion.DONE: 0.9,
            CatEmotion.PAUSED: 0.0,
        }[emotion]
        tail_offset = math.sin(self.animation_phase) * amplitude
        self.renderer.draw(
            self.widget_canvas,
            origin_x=58,
            origin_y=54 if emotion != CatEmotion.FOCUS else 50,
            pixel_scale=self.settings.catPixelScale,
            eye_state=eye_state,
            tail_offset=tail_offset,
            emotion=emotion,
            bubble_text=self.bubble_text,
        )
        status = self._status_text()
        self.widget_canvas.create_text(
            84,
            140,
            text=f"{status}",
            font=("Segoe UI", 9, "bold"),
            fill="#5b4a35",
        )

    def _status_text(self) -> str:
        mapping = {
            PomodoroMode.IDLE: "Idle",
            PomodoroMode.FOCUS: "Focus",
            PomodoroMode.SHORT_BREAK: "Break",
            PomodoroMode.DONE: "Done",
            PomodoroMode.PAUSED: "Paused",
        }
        return mapping[self.engine.mode]

    def _refresh_ui(self) -> None:
        self.status_var.set(self._status_text())
        self.time_var.set(self._format_time(self.engine.remaining_seconds))
        self.sessions_var.set(f"Completed today: {self.engine.completed_sessions_today}")
        self.progress["value"] = self.engine.progress() * 100

        mode = self.engine.mode
        self.start_button.state(["!disabled"] if mode in {PomodoroMode.IDLE, PomodoroMode.DONE} else ["disabled"])
        pause_text = "Resume" if mode == PomodoroMode.PAUSED else "Pause"
        self.pause_button.configure(text=pause_text)
        pause_enabled = mode in {PomodoroMode.FOCUS, PomodoroMode.SHORT_BREAK, PomodoroMode.PAUSED}
        self.pause_button.state(["!disabled"] if pause_enabled else ["disabled"])
        stop_enabled = mode in {PomodoroMode.FOCUS, PomodoroMode.SHORT_BREAK, PomodoroMode.PAUSED}
        self.stop_button.state(["!disabled"] if stop_enabled else ["disabled"])
        add_enabled = mode in {PomodoroMode.FOCUS, PomodoroMode.SHORT_BREAK, PomodoroMode.PAUSED}
        self.extra_button.state(["!disabled"] if add_enabled else ["disabled"])
        self.extra_button.configure(text="+5 min" if mode == PomodoroMode.SHORT_BREAK else "+10 min")
        self.skip_button.state(["!disabled"] if mode == PomodoroMode.SHORT_BREAK else ["disabled"])

    def _format_time(self, total_seconds: int) -> str:
        minutes, seconds = divmod(max(0, total_seconds), 60)
        return f"{minutes:02d}:{seconds:02d}"

    def _drain_windows_messages(self) -> None:
        msg = MSG()
        while USER32.PeekMessageW(ctypes.byref(msg), None, 0, 0, PM_REMOVE):
            USER32.TranslateMessage(ctypes.byref(msg))
            USER32.DispatchMessageW(ctypes.byref(msg))

    def quit(self) -> None:
        if self._is_quitting:
            return
        self._is_quitting = True
        for after_id in (self._tick_after_id,):
            if after_id and self.root.winfo_exists():
                try:
                    self.root.after_cancel(after_id)
                except tk.TclError:
                    pass
        self._tick_after_id = None
        self.tray_icon.destroy()
        if self.root.winfo_exists():
            try:
                position = {
                    "x": self.widget_window.winfo_x(),
                    "y": self.widget_window.winfo_y(),
                }
                self.settings.widgetPosition = position
                save_settings(self.settings)
            except tk.TclError:
                pass
            try:
                self.widget_window.destroy()
            except tk.TclError:
                pass
            try:
                self.control_window.destroy()
            except tk.TclError:
                pass
            try:
                self.root.withdraw()
            except tk.TclError:
                pass
            try:
                self.root.quit()
            except tk.TclError:
                pass
            try:
                self.root.destroy()
            except tk.TclError:
                pass

    def run(self) -> None:
        self.root.mainloop()


def main() -> None:
    app = NotchCatPomodoroApp()
    app.run()


if __name__ == "__main__":
    main()
