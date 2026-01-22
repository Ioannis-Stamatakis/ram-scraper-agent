from pydantic import BaseModel, field_validator
from typing import Literal


class RAMSpec(BaseModel):
    """RAM specification with validation."""

    ram_type: Literal["DDR4", "DDR5"]
    size: Literal["16GB", "32GB"]
    modules: Literal[1, 2]

    @field_validator('ram_type')
    @classmethod
    def validate_ram_type(cls, v: str) -> str:
        """Validate RAM type is DDR4 or DDR5."""
        v = v.upper()
        if v not in ["DDR4", "DDR5"]:
            raise ValueError("RAM type must be DDR4 or DDR5")
        return v

    @field_validator('size')
    @classmethod
    def validate_size(cls, v: str) -> str:
        """Validate size is 16GB or 32GB."""
        v = v.upper()
        if v not in ["16GB", "32GB"]:
            raise ValueError("Size must be 16GB or 32GB")
        return v

    @field_validator('modules')
    @classmethod
    def validate_modules(cls, v: int) -> int:
        """Validate module count is 1 or 2."""
        if v not in [1, 2]:
            raise ValueError("Module count must be 1 or 2")
        return v

    def __str__(self) -> str:
        """String representation for display."""
        modules_str = "single module" if self.modules == 1 else "kit (2 modules)"
        return f"{self.ram_type} {self.size} {modules_str}"

    def to_search_query(self) -> str:
        """Generate search query string."""
        module_str = "kit" if self.modules == 2 else ""
        return f"{self.ram_type} {self.size} {module_str}".strip()
