import sys
#from ui.main_interface import Interface
from config_parser import parse_config


def main():
    if len(sys.argv) != 2:
        sys.exit(1)
#aqui hay que comprobar que si ha devuelto None, es que algo ha salido mal, juraria que si algo esta mal no hay que imprimir nada
    config = parse_config(sys.argv[1])
    if config is None:
        exit(1)

if __name__ == "__main__":
    main()
