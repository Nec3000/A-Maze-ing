"""Read and validate the KEY=VALUE configuration file with pydantic."""
from pydantic import (BaseModel, Field, ValidationError, model_validator,
                      ConfigDict, field_validator, ValidationInfo)
from typing import Annotated, Any


MAX_WIDTH = 200
MAX_HEIGHT = 200

coord = Annotated[int, Field(ge=0)]


def extract_line(path: str) -> dict[str, str]:
    """Read the file into {KEY: value}, skipping blanks and # comments."""
    raw: dict[str, str] = {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line == "" or line.startswith("#"):
                continue
            if "=" not in line:
                raise ValueError(f"Wrong Line: missing '=' {line}")
            key, value = line.split("=", 1)
            raw[key.strip().upper()] = value.strip()
    return raw


def clean_errors(e: ValidationError) -> list[str]:
    """Turn pydantic errors into short "FIELD: message" lines."""
    cleaned: list[str] = []
    for err in e.errors():
        msg = err["msg"].removeprefix("Value error, ")
        field = ".".join(str(part) for part in err["loc"])
        if field:
            cleaned.append(f"{field}: {msg}")
        else:
            cleaned.append(msg)
    return cleaned


class Config(BaseModel):
    """Validated configuration (unknown keys are rejected)."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    WIDTH: int = Field(ge=2, le=MAX_WIDTH)
    HEIGHT: int = Field(ge=2, le=MAX_HEIGHT)
    ENTRY: tuple[coord, coord]
    EXIT: tuple[coord, coord]
    PERFECT: bool
    SEED: int | None = None
    OUTPUT_FILE: str = Field(min_length=1)
    CREATION: str = "dfs"
    SEARCH: str = "bfs"

    @field_validator("CREATION", "SEARCH", mode="before")
    @classmethod
    def algorithm_validator(cls, value: Any, info: ValidationInfo) -> str:
        """Lower-case the algorithm name and check it is supported."""
        if not isinstance(value, str):
            raise ValueError(f"{info.field_name} has to be a string")
        cleaned = value.strip().lower()
        accepted = (("dfs", "prim") if info.field_name == "CREATION"
                    else ("dfs", "bfs"))
        if cleaned not in accepted:
            options = ", ".join(repr(a) for a in accepted)
            raise ValueError(
                f"{info.field_name} must be in {options}, got {value!r}")
        return cleaned

    @field_validator("SEED", mode="before")
    @classmethod
    def SEED_validator(cls, value: Any) -> Any:
        """An empty SEED= means a random maze (None)."""
        if isinstance(value, str) and not value.strip():
            return None
        return value

    @field_validator("ENTRY", "EXIT", mode="before")
    @classmethod
    def parse_coord(cls, value: Any) -> Any:
        """Split "x,y" in two parts; pydantic then turns them into ints."""
        if not isinstance(value, str):
            return value
        parts = value.split(",")
        if len(parts) != 2:
            raise ValueError("Invalid coordinate: expected format: x,y")
        return (parts[0].strip(), parts[1].strip())

    @model_validator(mode="after")
    def validate_maze(self) -> "Config":
        """Entry and exit must be inside the maze and different."""
        for name, (x, y) in (("ENTRY", self.ENTRY), ("EXIT", self.EXIT)):
            if x >= self.WIDTH or y >= self.HEIGHT:
                raise ValueError(f"{name} is out of maze")
        if self.ENTRY == self.EXIT:
            raise ValueError("ENTRY and EXIT cannot be the same square")
        return self


def parse_config(path: str) -> Config | None:
    """Return the Config, or print the errors and return None."""
    try:
        raw = extract_line(path)
        return Config.model_validate(raw)
    except ValidationError as e:
        for error in clean_errors(e):
            print(error)
    except (OSError, ValueError) as e:
        print(e)
    return None
