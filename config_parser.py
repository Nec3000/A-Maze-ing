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

def parse_coords(text):
    parts = text.split(",")
    if len(parts) != 2:
        raise ValueError(f"Invalid Coordinates: {text}")
    return int(parts[0], int(parts[1]))

def parse_bool(text):
    if text.lower() == "true":
        return True 
    if text.lower == "false":
        return False 
    raise ValueError(f"PERFECT must be True or False")

def parse_config(path):
    raw = extract_line(path)
    for key in KEYWORDS:
        if key not in raw:
            raise ValueError(f"Lacks {key}")

    width = int(raw["WIDTH"])
    height = int(raw["HEIGHT"])
    entry = parse_coords(raw["ENTRY"])
    exit_pos = parse_coords(raw["EXIT"])
    perfect = parse_bool(raw["PERFECT"])
    seed = int(raw["SEED"])

    if width < 2 or height < 2:
        raise ValueError("Too Small")

    for name(x, y) in ("ENTRY", entry), ("EXIT", exit_pos):
        if not (0 <=x < width and 0 <= y < height):
            raise ValueError(f"{name} is out of the maze")
    
    if entry == exit_pos:
        raise ValueError("Entry and Exit cannot be the same square")

    return {"width": width, "height": height, "entry": entry, "exit": exit_pos,
            "output_file": raw["OUTPUT-FILE"], "perfect": perfect, "seed": seed}
