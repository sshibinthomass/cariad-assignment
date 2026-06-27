# HMI QA

Vision-based QA pipeline for coffee machine HMI screens. The project analyzes four photos of a German coffee-machine user interface and returns strict, machine-readable JSON describing the screen state, visible beverages, warnings, popups, available user actions, navigation elements, status bar details, and image quality notes.

This repository is based on the assignment in `Assignment.pdf`: design reusable vision prompts and example JSON outputs for one image at a time.

## What It Does

The current implementation runs the assignment as an automated Python pipeline:

1. Loads each configured HMI image.
2. Encodes the image as base64.
3. Sends it to an OpenAI vision model using LangChain structured output.
4. Uses a LangGraph workflow to:
   - classify the screen as a beverage menu, warning screen, or menu with popup
   - extract warnings/popups first
   - skip beverage extraction for full warning screens
   - extract beverage tiles for menu screens
5. Saves one JSON file per image plus one combined JSON summary.

## Project Structure

```text
.
+-- Assignment.pdf                 # Original assignment brief
+-- main.py                        # Entry point for running all image analyses
+-- pyproject.toml                 # Project metadata and dependencies
+-- .env.example                   # Example API key configuration
+-- hmi_qa/
|   +-- graph.py                   # LangGraph workflow
|   +-- models.py                  # Model wrappers and image encoding
|   +-- prompts.py                 # System and task prompts
|   +-- schemas.py                 # Pydantic structured output schemas
+-- results/                       # Generated JSON outputs
+-- PXL_*.jpg                      # Input HMI photos
```

## Requirements

- Python 3.11 or newer
- OpenAI API key

The dependency list includes `langchain-google-genai` and `.env.example` includes `GOOGLE_API_KEY`, but the active graph currently uses OpenAI only.

## Setup

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the project dependencies:

```powershell
pip install -e .
```

Create a `.env` file from the example:

```powershell
Copy-Item .env.example .env
```

Then set your OpenAI API key in `.env`:

```text
OPENAI_API_KEY=your_openai_api_key_here
GOOGLE_API_KEY=
```

## Run

From the project root:

```powershell
python main.py
```

The script processes the images configured in `hmi_qa/prompts.py`:

| Image ID | File |
| --- | --- |
| A | `PXL_20260226_135648215.jpg` |
| B | `PXL_20260226_135759187.jpg` |
| C | `PXL_20260226_135626385.jpg` |
| D | `PXL_20260226_135608433.jpg` |

## Output

Results are written to `results/` with a UTC timestamp:

```text
results/
+-- image_A_result_<timestamp>.json
+-- image_B_result_<timestamp>.json
+-- image_C_result_<timestamp>.json
+-- image_D_result_<timestamp>.json
+-- all_results_<timestamp>.json
```

Each result has this top-level shape:

```json
{
  "image_id": "A",
  "image_file": "PXL_20260226_135648215.jpg",
  "openai_analysis": {
    "screen_type": "beverage_menu",
    "beverages": [],
    "warnings": [],
    "popup": null,
    "user_actions": [],
    "navigation_elements": [],
    "status_bar": {
      "balance": "",
      "language": "",
      "brand": "",
      "other": ""
    },
    "image_quality_notes": []
  },
  "error": null,
  "generated_at": "2026-02-27T11:43:20.223465Z"
}
```

## Schema Overview

The structured output is defined in `hmi_qa/schemas.py`.

Main entities:

- `BeverageItem`: translated name, original German name, EUR price, availability
- `WarningInfo`: warning identifier, severity, original message, translation, recommended action
- `PopupInfo`: original popup text, translation, button labels
- `StatusBarInfo`: balance, language, brand, other status bar elements
- `ScreenAnalysis`: full analysis object for one HMI screen

Supported screen types:

- `beverage_menu`
- `warning_screen`
- `beverage_menu_with_popup`

## Notes

- German UI text is preserved in `original_*` fields and translated into English where requested.
- Prices such as `0,01 EUR` are normalized to floats such as `0.01`.
- `Nicht verfuegbar` is represented as `available: false`.
- Glare, reflections, and obscured text are captured in `image_quality_notes`.
- The project currently has no automated tests.
