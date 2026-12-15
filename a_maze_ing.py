from ui.main_interface import Interface
import sys
from config_parser.py import parse_config

def main():
    if len(sys.argv) != 2:
        sys.exit(1)
    config = parse_config(sys.argv[1])

if __name__ == "__main__":
    main()
