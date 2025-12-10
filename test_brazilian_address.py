"""Test Brazilian address validation."""

from google_maps_lib import validate_address, format_validation_message
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

console = Console()


def test_brazilian_address():
    """Test validating a Brazilian address."""
    console.print(Panel.fit(
        "[bold green]Brazilian Address Validation Test[/bold green]",
        border_style="green"
    ))
    
    # Test with a real Brazilian address
    street = "Rua Augusta"
    city = "São Paulo"
    state = "SP"
    zip_code = "01305-100"
    
    console.print(f"\n[cyan]Testing Brazilian Address:[/cyan]")
    console.print(f"Street: {street}")
    console.print(f"City: {city}")
    console.print(f"State: {state}")
    console.print(f"Zip: {zip_code}\n")
    
    # Validate
    result = validate_address(street, city, state, zip_code)
    
    # Display results
    table = Table(title="Google Maps Response")
    table.add_column("Field", style="cyan")
    table.add_column("Value", style="green")
    
    table.add_row("Valid", "✓ Yes" if result["valid"] else "✗ No")
    table.add_row("Formatted Address", result["formatted_address"] or "N/A")
    
    if result["components"]:
        for key, value in result["components"].items():
            table.add_row(f"  {key.upper()}", value)
    
    if result["error"]:
        table.add_row("Error", result["error"])
    
    console.print(table)
    
    # Show formatted message
    msg = format_validation_message(result)
    console.print(Panel(msg, title="User Message", border_style="yellow"))
    
    # Show what would be stored
    console.print("\n[bold cyan]Data that will be stored in Patient object:[/bold cyan]")
    storage_table = Table()
    storage_table.add_column("Field", style="cyan")
    storage_table.add_column("Value", style="magenta")
    
    if result["components"]:
        components = result["components"]
        
        # Build street as it would be in the handler
        validated_street = street
        if "street_number" in components and "route" in components:
            validated_street = f"{components['street_number']} {components['route']}"
        elif "route" in components:
            validated_street = components['route']
        
        storage_table.add_row("street", validated_street)
        storage_table.add_row("city", components.get("city") or city)
        storage_table.add_row("state", components.get("state") or state)
        storage_table.add_row("zip_code", components.get("zip_code") or zip_code)
    
    console.print(storage_table)


if __name__ == "__main__":
    test_brazilian_address()
