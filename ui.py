"""Terminal UI components for the Health AI Assistant."""

import sys
import time
import logging
from typing import Optional
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.table import Table
from rich.markdown import Markdown
from yaspin import yaspin
import questionary
from questionary import Style

logger = logging.getLogger(__name__)

# Initialize rich console for all UI operations
console = Console()

# ============================================================
# COLORS AND STYLES
# ============================================================

COLORS = {
    "primary": "cyan",
    "success": "green",
    "warning": "yellow",
    "error": "red",
    "accent": "magenta",
    "neutral": "white",
}


# ============================================================
# SPINNER UTILITIES
# ============================================================

def show_loading(text: str = "Loading...") -> yaspin:
    """Create and return a loading spinner.
    
    Args:
        text: Text to display while loading
        
    Returns:
        yaspin spinner instance
    """
    spinner = yaspin(text=text, spinner="dots", color=COLORS["primary"])
    return spinner


# ============================================================
# INPUT UTILITIES
# ============================================================

def get_user_input(prompt: str = "You") -> str:
    """Get colored user input with a panel.
    
    Args:
        prompt: The prompt label
        
    Returns:
        User input string
    """
    # Create styled prompt
    prompt_text = Text(f"{prompt}: ", style=f"bold {COLORS['primary']}")
    user_input = console.input(prompt_text)
    return user_input


# ============================================================
# TEXT DISPLAY WITH TYPEWRITER ANIMATION
# ============================================================

def typewriter_print(
    text: str,
    delay: float = 0.02,
    style: Optional[str] = None,
    panel: bool = False,
    panel_title: str = "Assistant",
) -> None:
    """Print text with typewriter animation effect.
    
    Args:
        text: Text to display
        delay: Delay between characters in seconds
        style: Rich style to apply
        panel: Whether to wrap in a panel
        panel_title: Title for the panel if panel=True
    """
    if panel:
        # For panel output, render the full text first, then animate
        styled_text = Text(text, style=style) if style else Text(text)
        panel_obj = Panel(
            styled_text,
            title=panel_title,
            border_style=COLORS["primary"],
            expand=False,
        )
        console.print(panel_obj)
    else:
        # Character-by-character animation
        for char in text:
            console.print(char, end="", style=style)
            sys.stdout.flush()
            time.sleep(delay)
        console.print()  # New line at the end


def stream_response(
    text_generator,
    style: Optional[str] = None,
    panel: bool = True,
    panel_title: str = "Assistant",
) -> str:
    """Print streamed response with typewriter animation in a panel.
    
    Args:
        text_generator: Generator yielding text chunks
        style: Rich style to apply
        panel: Whether to wrap in a panel
        panel_title: Title for the panel if panel=True
        
    Returns:
        The full text that was streamed
    """
    from rich.live import Live
    
    full_text = ""
    
    # Stream text with animation and real-time panel update
    with Live(
        Text("", style=style),
        console=console,
        refresh_per_second=60,
        transient=False,
    ) as live:
        for chunk in text_generator:
            full_text += chunk
            # Update the live display with the accumulated text
            styled_text = Text(full_text, style=style)
            if panel:
                panel_obj = Panel(
                    styled_text,
                    title=panel_title,
                    border_style=COLORS["primary"],
                    expand=False,
                )
                live.update(panel_obj)
            else:
                live.update(styled_text)
            
            time.sleep(0.02)  # Consistent typewriter delay
    
    console.print()  # New line at the end
    return full_text


# ============================================================
# PANEL AND FORMATTING UTILITIES
# ============================================================

def print_panel(
    content: str,
    title: str = "",
    style: str = "cyan",
    expand: bool = False,
) -> None:
    """Print text in a styled panel.
    
    Args:
        content: Panel content
        title: Panel title
        style: Border style color
        expand: Whether to expand to terminal width
    """
    panel = Panel(
        content,
        title=title,
        border_style=style,
        expand=expand,
    )
    console.print(panel)


def print_status(message: str, status: str = "info") -> None:
    """Print a status message with color-coded indicator.
    
    Args:
        message: Status message
        status: Type of status (info, success, warning, error)
    """
    status_color = COLORS.get(status, COLORS["neutral"])
    status_text = Text(f"[{status.upper()}] {message}", style=f"bold {status_color}")
    console.print(status_text)


def print_markdown(content: str, title: str = "") -> None:
    """Print markdown-formatted content.
    
    Args:
        content: Markdown content
        title: Optional title for panel
    """
    md = Markdown(content)
    if title:
        panel = Panel(md, title=title, border_style=COLORS["primary"])
        console.print(panel)
    else:
        console.print(md)


def print_header(text: str) -> None:
    """Print a styled header.
    
    Args:
        text: Header text
    """
    header = Text(text, style=f"bold {COLORS['primary']}")
    console.print("\n")
    console.print(header)
    console.print("=" * len(text), style=COLORS["primary"])


def print_section_title(text: str) -> None:
    """Print a section title with accent color.
    
    Args:
        text: Section title
    """
    title = Text(f"➜ {text}", style=f"bold {COLORS['accent']}")
    console.print(title)


def format_bold(text: str) -> Text:
    """Create bold styled text.
    
    Args:
        text: Text to format
        
    Returns:
        Rich Text object with bold style
    """
    return Text(text, style="bold")


def format_italic(text: str) -> Text:
    """Create italic styled text.
    
    Args:
        text: Text to format
        
    Returns:
        Rich Text object with italic style
    """
    return Text(text, style="italic")


def format_colored(text: str, color: str = "cyan") -> Text:
    """Create colored text.
    
    Args:
        text: Text to format
        color: Color name
        
    Returns:
        Rich Text object with color
    """
    return Text(text, style=color)


# ============================================================
# TABLE UTILITIES
# ============================================================

def print_patient_data_table(patient_data: dict) -> None:
    """Print patient data in a formatted table.
    
    Args:
        patient_data: Dictionary of patient information
    """
    table = Table(title="Patient Information", border_style=COLORS["primary"])
    table.add_column("Field", style=f"bold {COLORS['accent']}")
    table.add_column("Value", style=COLORS["neutral"])
    
    for key, value in patient_data.items():
        # Format key with proper spacing and capitalization
        formatted_key = key.replace("_", " ").title()
        table.add_row(formatted_key, str(value) if value else "—")
    
    console.print(table)


def print_doctors_table(doctors_data: list) -> None:
    """Print available doctors and their schedules in a formatted table.
    
    Args:
        doctors_data: List of doctor dictionaries with availability
    """
    table = Table(
        title="🏥 Available Doctors and Schedules",
        border_style=COLORS["primary"],
        show_header=True,
        header_style=f"bold {COLORS['accent']}"
    )
    
    table.add_column("ID", style=f"bold {COLORS['primary']}", justify="center")
    table.add_column("Doctor Name", style="bold cyan")
    table.add_column("Specialty", style="magenta")
    table.add_column("Available Slots", style=COLORS["neutral"])
    
    for doctor in doctors_data:
        # Format available slots
        slots_text = []
        for slot in doctor["available_slots"]:
            slots_text.append(
                f"• {slot['weekday']}, {slot['date']}\n  {slot['time']}"
            )
        slots_formatted = "\n\n".join(slots_text)
        
        table.add_row(
            doctor["provider_id"],
            doctor["name"],
            doctor["specialty"],
            slots_formatted
        )
    
    console.print("\n")
    console.print(table)
    console.print("\n")


def interactive_doctor_selection(doctors_data: list) -> dict:
    """Interactive menu for selecting a doctor and appointment time with arrow key navigation.
    
    Args:
        doctors_data: List of doctor dictionaries with availability
        
    Returns:
        Dictionary with selected provider_id, appointment_datetime, and doctor name
    """
    # Custom style for questionary
    custom_style = Style([
        ('qmark', 'fg:#673ab7 bold'),       # Question mark
        ('question', 'bold'),                # Question text
        ('answer', 'fg:#00bcd4 bold'),      # Selected answer
        ('pointer', 'fg:#673ab7 bold'),     # Pointer (>)
        ('highlighted', 'fg:#00bcd4 bold'), # Highlighted choice
        ('selected', 'fg:#00bcd4'),         # Selected choice
        ('separator', 'fg:#cc5454'),        # Separator
        ('instruction', ''),                # Instruction text
        ('text', ''),                       # Plain text
        ('disabled', 'fg:#858585 italic')   # Disabled choices
    ])
    
    # Step 1: Select a doctor
    console.print()
    console.print(Text("📋 Select a Doctor", style=f"bold {COLORS['primary']}"))
    console.print()
    
    # Create choices for doctors
    doctor_choices = []
    for doctor in doctors_data:
        choice_text = f"{doctor['name']} - {doctor['specialty']}"
        doctor_choices.append({
            'name': choice_text,
            'value': doctor
        })
    
    selected_doctor = questionary.select(
        "Use arrow keys to navigate, Enter to select:",
        choices=doctor_choices,
        style=custom_style,
        use_shortcuts=False,
        use_arrow_keys=True,
        instruction=" "
    ).ask()
    
    if not selected_doctor:
        # User cancelled (Ctrl+C)
        raise KeyboardInterrupt("Selection cancelled")
    
    console.print()
    console.print(
        Text(f"✓ Selected: ", style=f"bold {COLORS['success']}"),
        Text(f"{selected_doctor['name']}", style="bold cyan")
    )
    console.print()
    
    # Step 2: Select an appointment time
    console.print(
        Text(f"📅 Available Appointments for {selected_doctor['name']}", 
             style=f"bold {COLORS['primary']}")
    )
    console.print()
    
    # Create choices for time slots
    slot_choices = []
    for slot in selected_doctor["available_slots"]:
        choice_text = f"{slot['weekday']}, {slot['date']} at {slot['time']}"
        slot_choices.append({
            'name': choice_text,
            'value': slot
        })
    
    selected_slot = questionary.select(
        "Use arrow keys to navigate, Enter to select:",
        choices=slot_choices,
        style=custom_style,
        use_shortcuts=False,
        use_arrow_keys=True,
        instruction=" "
    ).ask()
    
    if not selected_slot:
        # User cancelled (Ctrl+C)
        raise KeyboardInterrupt("Selection cancelled")
    
    console.print()
    console.print(
        Text("✓ Selected: ", style=f"bold {COLORS['success']}"),
        Text(f"{selected_slot['weekday']}, {selected_slot['date']} at {selected_slot['time']}", 
             style="bold cyan")
    )
    console.print()
    
    # Convert to datetime format (YYYY-MM-DD HH:MM)
    # Parse time from "09:00 AM" format to "09:00" 24-hour format
    time_str = selected_slot['time']
    from datetime import datetime
    time_obj = datetime.strptime(time_str, "%I:%M %p")
    time_24h = time_obj.strftime("%H:%M")
    
    appointment_datetime = f"{selected_slot['date']} {time_24h}"
    
    return {
        "provider_id": selected_doctor["provider_id"],
        "doctor_name": selected_doctor["name"],
        "appointment_datetime": appointment_datetime,
        "display_time": selected_slot['time'],
        "weekday": selected_slot['weekday']
    }


# ============================================================
# INITIALIZATION
# ============================================================

def print_welcome_message() -> None:
    """Print a welcome message for the application."""
    welcome_text = """
[bold cyan]😊 Welcome to Health AI Assistant[/bold cyan]

Your AI-powered medical appointment scheduler.
Answer a few questions to schedule your consultation.
"""
    print_panel(welcome_text.strip(), title="Health AI Assistant", style="cyan")


def print_exit_message(patient_data: dict) -> None:
    """Print exit message with collected patient data.
    
    Args:
        patient_data: Dictionary of collected patient information
    """
    console.print("\n")
    print_status("Thank you for using Health AI Assistant!", status="success")
    
    if patient_data:
        console.print(Text("\nCollected Information:", style=f"bold {COLORS['primary']}"))
        print_patient_data_table(patient_data)
    
    console.print()
