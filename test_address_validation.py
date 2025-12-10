"""Test script for Google Maps address validation."""

from google_maps_lib import validate_address, format_validation_message
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()


def test_address(street: str, city: str, state: str, zip_code: str, description: str):
    """Test a single address validation."""
    console.print(f"\n[bold cyan]Testing: {description}[/bold cyan]")
    console.print(f"Input: {street}, {city}, {state} {zip_code}")
    
    # Validate address
    result = validate_address(street, city, state, zip_code)
    
    # Display results in a table
    table = Table(title="Validation Result")
    table.add_column("Field", style="cyan")
    table.add_column("Value", style="green")
    
    table.add_row("Valid", "✓ Yes" if result["valid"] else "✗ No")
    table.add_row("Formatted Address", result["formatted_address"] or "N/A")
    table.add_row("Error", result["error"] or "None")
    
    if result["components"]:
        table.add_row("Components", str(result["components"]))
    
    console.print(table)
    
    # Display formatted message
    msg = format_validation_message(result)
    console.print(Panel(msg, title="User-Facing Message", border_style="yellow"))
    
    return result


def main():
    """Run address validation tests."""
    console.print(Panel.fit(
        "[bold green]Google Maps Address Validation Test[/bold green]\n"
        "Testing various address scenarios",
        border_style="green"
    ))
    
    # Test 1: Valid real address
    test_address(
        street="1600 Amphitheatre Parkway",
        city="Mountain View",
        state="CA",
        zip_code="94043",
        description="Valid Google HQ address"
    )
    
    # Test 2: Valid address with abbreviation
    test_address(
        street="123 Main St",
        city="San Francisco",
        state="CA",
        zip_code="94102",
        description="Address with street abbreviation"
    )
    
    # Test 3: Valid address - White House
    test_address(
        street="1600 Pennsylvania Avenue NW",
        city="Washington",
        state="DC",
        zip_code="20500",
        description="White House address"
    )
    
    # Test 4: Potentially invalid address
    test_address(
        street="99999 Fake Street",
        city="Nowhere",
        state="XX",
        zip_code="00000",
        description="Likely invalid address"
    )
    
    # Test 5: Partial/incomplete address
    test_address(
        street="Main Street",
        city="Springfield",
        state="IL",
        zip_code="62701",
        description="Generic street name in Springfield, IL"
    )
    
    # Test 6: Custom address input
    console.print("\n" + "="*60)
    console.print("[bold yellow]Custom Address Test[/bold yellow]")
    console.print("="*60 + "\n")
    
    try:
        street = console.input("[cyan]Enter street address: [/cyan]")
        city = console.input("[cyan]Enter city: [/cyan]")
        state = console.input("[cyan]Enter state (2-letter code): [/cyan]")
        zip_code = console.input("[cyan]Enter zip code: [/cyan]")
        
        test_address(street, city, state, zip_code, "User-provided address")
    except (KeyboardInterrupt, EOFError):
        console.print("\n[yellow]Skipping custom address test[/yellow]")
    
    console.print("\n[bold green]✓ Testing complete![/bold green]\n")


if __name__ == "__main__":
    main()
