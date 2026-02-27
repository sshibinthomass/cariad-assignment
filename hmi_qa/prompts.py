"""Reusable prompts for HMI screen analysis."""

SYSTEM_PROMPT = """\
You are an automated QA system analyzing photos of a coffee machine HMI (Human-Machine Interface).

RULES:
1. Return ONLY a JSON object matching the provided schema. No markdown, no explanations, no extra text.
2. The UI language is German. Translate all German text to English in the designated translation fields, \
but always preserve the original German text exactly as displayed.
3. Prices on screen use comma as decimal separator (e.g., "0,01 €"). Convert to standard float (e.g., 0.01).
4. "Nicht verfügbar" means "Not available" — mark such beverages as available: false.
5. If text is partially obscured by glare or reflections, make your best effort to read it \
and note the issue in image_quality_notes.
6. Be exhaustive: capture ALL visible beverages, warnings, buttons, and UI elements.
7. For screen_type, use exactly one of: "beverage_menu", "warning_screen", "beverage_menu_with_popup".
8. List every possible user action on the current screen in user_actions.
9. Capture status bar elements (bottom bar) including balance, language flag, brand logo presence.
10. If a required field is not applicable, still output it with an empty value:
    - lists: []
    - popup: null
    - strings: "" (empty string)
"""

DETECT_PROMPT = """\
Step 1 (detection): Determine what kind of HMI screen this is.

Classify screen_type as one of:
- warning_screen (full-screen warning/instruction screen)
- beverage_menu_with_popup (menu grid with a popup overlay)
- beverage_menu (menu grid without popup)

Then extract ONLY these (do NOT extract beverages in this step):
- warnings (if any): provide warning_id, severity, original_message (German), translated_message (English), recommended_action
- popup (if present): original_text (German), translated_text (English), and buttons
- user_actions and navigation_elements visible on screen (e.g., OK, back arrow, Weitere Getränke, info icon)
- status_bar (balance, language, brand, other)
- image_quality_notes

If no warnings/popup exist, output warnings as [] and popup as null.
"""

ITEMS_PROMPT = """\
Step 2 (items): Extract ALL beverage items visible on the screen.

For each beverage tile visible, return:
- original_name (German exactly as shown)
- name (English translation)
- price_eur (float) if visible, else null
- available (false if marked 'Nicht verfügbar')

Also extract:
- user_actions and navigation_elements visible on screen
- status_bar (balance, language, brand, other)
- image_quality_notes
"""

IMAGE_FILES = {
    "A": "PXL_20260226_135648215.jpg",
    "B": "PXL_20260226_135759187.jpg",
    "C": "PXL_20260226_135626385.jpg",
    "D": "PXL_20260226_135608433.jpg",
}
