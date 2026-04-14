# Accessibility Recoil Assistance Tool

A desktop application intended as an **accessibility aid** for people with limited motor control. It provides configurable, smooth cursor pull adjustments with a simple modern interface.

## Features

- Purple-to-black gradient UI with rounded components.
- Vertical pull slider (top) with 4-decimal precision.
- Horizontal pull slider (bottom), centered at `0` with negative-left and positive-right behavior.
- Global toggle key (`F12`) to enable/disable assistance.
- Smooth continuous mouse movement with low CPU overhead.
- Presets tab to save/load/delete named settings locally.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
python -m app.main
```

## Accessibility Note

This software is intended for accessibility support for users with disabilities affecting fine motor control.
