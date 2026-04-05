# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Single-file vanilla HTML/CSS/JS calculator. No build tools, no dependencies, no package manager.

## Running

Open `calculator.html` directly in a browser:

```bash
start calculator.html   # Windows
```

## Architecture

Everything lives in `calculator.html` as one file:

- **CSS** — 3D dark-mode style using `perspective`, `rotateX/Y`, layered `box-shadow`, and Neumorphism buttons. The display uses a CRT scanline overlay and green phosphor glow (`#00ff88`).
- **HTML** — Grid layout of 17 buttons (4×4 + zero spanning 2 columns).
- **JS** — State: `current` (string), `prev` (number|null), `op` (string|null), `reset` (bool). No frameworks, no modules.

### Key JS logic

- `input()` / `inputDot()` — append to `current`; guards max 12 chars
- `setOp()` — saves `prev`, sets `op`, triggers chained calculation if already mid-expression
- `calculate(chain)` — evaluates `prev op current`; `chain=true` skips resetting op/prev (for sequential ops)
- Keyboard events mapped at the bottom of the script

## 응답 지침

- 모든 결과값, 설명, 안내 메시지는 **반드시 한국어**로 작성한다.

## Style conventions

- Colors: background `#1a1a1a` → `#0d0d1a`, buttons `#3a3a50`, operators purple `#aa88ff`, equals green `#00cc66`, clear red `#ff6b6b`
- All button 3D effects are pure CSS (no JS class toggling needed for press animation — use `:active`)
