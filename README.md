# Notch Cat Pomodoro

Windows desktop Pomodoro widget implemented with Python and `tkinter`.

## Run

```powershell
python app.py
```

## Features

- draggable always-on-top desktop widget
- tray icon with open/quit actions
- focus and break timer presets (`25/5`, `50/10`)
- in-memory completed session count
- bubble messages and tray balloon notifications
- local JSON settings persistence for widget position

## Test

```powershell
python -m unittest discover -s tests
```
