from pydantic import BaseModel, Field, ValidationError, model_validator
from typing import Annotated


MAX_WIDTH = 200
MAX_HEIGHT = 200

coord = Annotated[int, Field(ge=0)]


def extract_line(path):
    raw = {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line == "" or line.startswith("#"):
                continue
            if "=" not in line:
                raise ValueError(f"Wrong Line: {line}")
            key, value = line.split("=", 1)
            raw[key.strip().upper()] = value.strip()
    return raw


KEYWORDS = ("WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT")


# si quieres probarlo instala pydantic, en el requirements lo tienes
# si quieres añadir validaciones extra, en validate_config las pones con ifs y raises
# si quieres añadir alguna atributo de temas o algo un atributo nuevo
# otra cosa, en la parte grafica mete tu docstring, bueno en todo lo que hagas
class Config(BaseModel):
    width: int = Field(ge=2, le=MAX_WIDTH)
    height: int = Field(ge=2, le=MAX_HEIGHT)
    entry: tuple[coord, coord]
    exitt: tuple[coord, coord]
    perfect: bool = True
    seed: int | None = None
    creation: str = "dfs"
    search: str = "dfs"

    @model_validator(mode="after")
    def validate_config(self):
        if self.width < 2 or self.height < 2:
            raise ValueError(
                "Too Small")
        if self.width >= MAX_WIDTH or self.height >= MAX_HEIGHT:
            raise ValueError(
                f"[ERROR]: Too Big, Max is {MAX_WIDTH}x{MAX_HEIGHT}")
        if (not self.entry[0] in range(self.width)
           or not self.entry[1] in range(self.height)):
            raise ValueError(
                "[ERROR]: Entry is out of maze")
        if (not self.exitt[0] in range(self.width)
           or not self.exitt[1] in range(self.height)):
            raise ValueError(
                "[ERROR]: Exit is out of maze")
        if self.entry == self.exitt:
            raise ValueError(
                "[ERROR]: Entry and Exit cannot be the same square")
        if self.creation not in ["dfs", "prim"]:
            raise ValueError(
                "[ERROR]: Unkown creation algorithm"
            )
        if self.search not in ["dfs", "bfs"]:
            raise ValueError(
                "[ERROR]: Unkown search algorithm"
            )
        return self


def clean_errors(e: ValidationError) -> list[str]:
    cleaned: list[str] = []
    for err in e.errors():
        msg = err["msg"].removeprefix("Value error, ")
        field = ".".join(str(part) for part in err["loc"])
        if field:
            cleaned.append(f"{field}: {msg}")
        else:
            cleaned.append(msg)
    return cleaned


def parse_coord(value: str) -> tuple[int, int]:
    try:
        parts = value.split(",")

        if len(parts) != 2 or not all(p.strip() for p in parts):
            raise ValueError("Expected format: x,y")

        return tuple(map(int, parts))

    except ValueError:
        raise ValueError(f"Invalid coordinate: '{value}'. Expected format: x,y")


# Falta manejo de errores del fichero en extract line, puede lanzar excepciones
def parse_config(path) -> Config | None:
    raw = extract_line(path)
    for key in KEYWORDS:
        if key not in raw:
            raise ValueError(f"Lacks {key}")

    width = raw["WIDTH"]
    height = raw["HEIGHT"]
    try:
        entry = parse_coord(raw["ENTRY"])
        exitt = parse_coord(raw["EXIT"])
    except ValueError as e:
        print(e)
        return None
    perfect = raw["PERFECT"]
    seed = raw["SEED"] if raw.get("SEED") is not None else None
    creation = raw["CREATION"] if raw.get("CREATION") is not None else "dfs"
    search = raw["SEARCH"] if raw.get("SEARCH") is not None else "dfs"
    try:
        return Config(
            width=width,
            height=height,
            entry=entry,
            exitt=exitt,
            perfect=perfect,
            seed=seed,
            creation=creation,
            search=search
        )
    except ValidationError as e:
        for error in clean_errors(e):
            print(error)
        return None
