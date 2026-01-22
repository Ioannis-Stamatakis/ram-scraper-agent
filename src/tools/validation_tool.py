from smolagents import tool
from pydantic import ValidationError
from src.models.ram_spec import RAMSpec


@tool
def validate_ram_specs(ram_type: str, size: str, modules: int) -> dict:
    """
    Validates user input for RAM specifications.

    Args:
        ram_type: Must be 'DDR4' or 'DDR5'
        size: Must be '16GB' or '32GB'
        modules: Must be 1 or 2

    Returns:
        dict: Validated specifications with keys: ram_type, size, modules, valid
    """
    try:
        # Normalize inputs
        ram_type = ram_type.upper().strip()
        size = size.upper().strip()
        if not size.endswith('GB'):
            size = f"{size}GB"

        # Try to convert modules to int if it's a string
        if isinstance(modules, str):
            modules = int(modules)

        # Validate using Pydantic model
        spec = RAMSpec(ram_type=ram_type, size=size, modules=modules)

        return {
            "ram_type": spec.ram_type,
            "size": spec.size,
            "modules": spec.modules,
            "valid": True,
            "message": f"Valid specification: {spec}"
        }

    except ValidationError as e:
        return {
            "valid": False,
            "message": f"Validation error: {e}",
            "errors": str(e)
        }
    except Exception as e:
        return {
            "valid": False,
            "message": f"Error: {str(e)}"
        }
