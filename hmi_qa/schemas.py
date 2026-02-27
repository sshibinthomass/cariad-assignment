"""Pydantic models defining the structured output schema for HMI screen analysis."""

from typing import Literal, Optional

from pydantic import BaseModel, Field


class BeverageItem(BaseModel):
    name: str = Field(description="Beverage name translated to English")
    original_name: str = Field(description="Beverage name exactly as displayed on screen (German)")
    price_eur: Optional[float] = Field(
        default=None,
        description="Price in EUR as a float (convert comma decimal to dot, e.g. 0,01 -> 0.01). Null if not visible.",
    )
    available: bool = Field(description="True if the beverage can be selected, False if marked 'Nicht verfügbar'")


class WarningInfo(BaseModel):
    warning_id: str = Field(description="Short snake_case identifier, e.g. 'water_tank_low'")
    severity: Literal["info", "warning", "error"] = Field(description="Severity level of the warning")
    original_message: str = Field(description="Full warning text in original German")
    translated_message: str = Field(description="Warning text translated to English")
    recommended_action: str = Field(description="What the user should do to resolve this warning")


class PopupInfo(BaseModel):
    original_text: str = Field(description="Full popup text in original German")
    translated_text: str = Field(description="Popup text translated to English")
    buttons: list[str] = Field(description="List of button labels visible in the popup")


class StatusBarInfo(BaseModel):
    balance: str = Field(description="Displayed balance/credit, e.g. '0.00 EUR'")
    language: str = Field(description="Language shown, e.g. 'German'")
    brand: str = Field(description="Brand name if visible, empty string otherwise")
    other: str = Field(description="Any other status bar elements, empty string if none")


class ScreenAnalysis(BaseModel):
    screen_type: Literal["beverage_menu", "warning_screen", "beverage_menu_with_popup"] = Field(
        description="The type of screen being displayed"
    )
    beverages: list[BeverageItem] = Field(
        description="All beverages visible on screen, including unavailable ones. Empty list if none.",
    )
    warnings: list[WarningInfo] = Field(
        description="Any warnings or alerts displayed on screen. Empty list if none.",
    )
    popup: Optional[PopupInfo] = Field(
        description="Popup/dialog overlay if one is present, null otherwise",
    )
    user_actions: list[str] = Field(
        description="List of actions the user can take on this screen (e.g. 'Select Espresso', 'Press OK')"
    )
    navigation_elements: list[str] = Field(
        description="Navigation buttons and controls visible (e.g. 'Weitere Getränke', 'OK', back arrow)"
    )
    status_bar: StatusBarInfo = Field(
        description="Information from the bottom status bar",
    )
    image_quality_notes: list[str] = Field(
        description="Any image quality issues like glare, reflections, or obscured text. Empty list if none.",
    )


class DetectionResult(BaseModel):
    """Step 1 output: detect warning/popup and classify the screen."""

    screen_type: Literal["beverage_menu", "warning_screen", "beverage_menu_with_popup"] = Field(
        description="The type of screen being displayed"
    )
    warnings: list[WarningInfo] = Field(
        description="Any warnings or alerts displayed on screen. Empty list if none.",
    )
    popup: Optional[PopupInfo] = Field(
        description="Popup/dialog overlay if one is present, null otherwise",
    )
    user_actions: list[str] = Field(
        description="List of actions the user can take on this screen (e.g. 'Press OK')"
    )
    navigation_elements: list[str] = Field(
        description="Navigation buttons and controls visible (e.g. 'OK', back arrow, 'Weitere Getränke')"
    )
    status_bar: StatusBarInfo = Field(
        description="Information from the bottom status bar",
    )
    image_quality_notes: list[str] = Field(
        description="Any image quality issues like glare, reflections, or obscured text. Empty list if none.",
    )


class MenuItemsResult(BaseModel):
    """Step 2 output: extract beverage items for menu screens."""

    beverages: list[BeverageItem] = Field(
        description="All beverages visible on screen, including unavailable ones. Empty list if none.",
    )
    user_actions: list[str] = Field(
        description="List of actions the user can take on this screen (e.g. 'Select Espresso')"
    )
    navigation_elements: list[str] = Field(
        description="Navigation buttons and controls visible (e.g. 'Weitere Getränke', settings icon)"
    )
    status_bar: StatusBarInfo = Field(
        description="Information from the bottom status bar",
    )
    image_quality_notes: list[str] = Field(
        description="Any image quality issues like glare, reflections, or obscured text. Empty list if none.",
    )
