import argparse
from pathlib import Path

from .lexer import tokenize
from .parser import Parser
from .interpreter import Interpreter


def main():
    ap = argparse.ArgumentParser(description="EconomicsDSL CLI")
    ap.add_argument("file", help="Path to .eco model")
    args = ap.parse_args()

    src_path = Path(args.file)
    text = src_path.read_text()
    tokens = tokenize(text)
    parser = Parser(tokens)
    models = parser.parse()
    interp = Interpreter()
    interp.eval_models(models)


if __name__ == "__main__":
    main()









