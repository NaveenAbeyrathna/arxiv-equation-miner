import random
import re 
import re,os

from pathlib import Path
from arxiv_equation_miner import config


class EquationExtractor:
    """
    extracts equations from LaTeX source files.
    """

    def __init__(self, raw_dir, seed):
        self.raw_dir = Path(raw_dir)
        self.seed = seed

    def extract_equations(self, paper_id):
        """
        returns a list of equations found in the paper's LaTeX source.
        """
        tex_file = self.raw_dir / f"{paper_id}.tex"
        if not tex_file.exists():
            return []

        with open(tex_file, encoding="utf-8") as f:
            tex = f.read()

        equations = []
        for marker in config.EQUATION_MARKERS:
            pattern = re.escape(marker) + r"(.*?)" + re.escape(marker.replace("\\begin", "\\end"))
            matches = re.findall(pattern, tex, flags=re.DOTALL)
            equations.extend(matches)

        return equations