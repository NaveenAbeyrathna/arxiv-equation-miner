import random,time,tarfile,io,requests,gzip,json
from arxiv_equation_miner import config
import xml.etree.ElementTree as ET
from pathlib import Path



PHYSICS = {"astro-ph", "cond-mat", "gr-qc", "hep-ex", "hep-lat", "hep-ph",
           "hep-th", "math-ph", "nlin", "nucl-ex", "nucl-th", "physics", "quant-ph"}

EQUATION_MARKERS = ["\\begin{equation", "\\begin{align", "\\[", "$$"]


class PaperSelector:
    """
    selects papers with a fixed seed and downloads their LaTeX source.
    The LaTeX source is saved in the raw_dir, and the paper IDs are returned.
    """

    def __init__(self, ids_file, raw_dir, seed, n_papers=50, delay=15):
        self.ids_file = Path(ids_file)
        self.raw_dir = Path(raw_dir)
        self.seed = seed
        self.n_papers = n_papers
        self.delay = delay
        self.raw_dir.mkdir(parents=True, exist_ok=True)

    
    def load_ids(self):
        ids = []
        with open(self.ids_file, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line != "":
                    ids.append(line)
        return ids

    def shuffle_ids(self, ids):
        rng = random.Random(self.seed)   # same seed 
        shuffled = list(ids)
        rng.shuffle(shuffled)
        return shuffled

    
    def download_source(self, paper_id):
        """
        returns the paper's LaTeX as one string, or None if it fails.
        
        """
        
        url = "https://export.arxiv.org/e-print/" + paper_id
        response = requests.get(url, timeout=60)

        time.sleep(self.delay)           
        if response.status_code != 200:
            return None
        return self.read_tex(response.content)

    def read_tex(self, data):
        """
        source is either a tar archive or a single gzipped .tex file.
        
        """
        
        try:
            archive = tarfile.open(fileobj=io.BytesIO(data))
            parts = []
            for member in archive.getmembers():
                if member.name.endswith(".tex"):
                    file = archive.extractfile(member)
                    if file is not None:
                        parts.append(file.read().decode("utf-8", errors="ignore"))
            if len(parts) == 0:
                return None
            return ("\n".join(parts))
        except tarfile.ReadError:
            pass
        try:
            return gzip.decompress(data).decode("utf-8", errors="ignore")
        except OSError:
            return None  
        
    
    def has_equation(self, tex):
        clean_lines = []
        for line in tex.split("\n"):
            if "%" in line:
                line = line.split("%")[0] # skip macro def,\[ inside them is not an eq

            if "\\def" in line or "\\newcommand" in line:
                continue
            clean_lines.append(line)
        clean = "\n".join(clean_lines)
        clean = clean.replace("\\\\[", "") # remove line-spacing like \\[2pt], not an eq

        for marker in EQUATION_MARKERS:
            if marker in clean:
                return True
        return False


    
    def select(self):
        ids = self.shuffle_ids(self.load_ids())
        selected = []
        for paper_id in ids:
            if len(selected) >= self.n_papers:
                break
            print("Trying", paper_id)
            tex = self.download_source(paper_id)
            if tex is None:
                print("  no LaTeX source, skipped")
                continue
            if not self.has_equation(tex):
                print("  no display equations, skipped")
                continue
            file_name = paper_id.replace("/", "_") + ".tex"
            with open(self.raw_dir / file_name, "w", encoding="utf-8") as f:
                f.write(tex)
            selected.append(paper_id)
            print("  kept (" + str(len(selected)) + "/" + str(self.n_papers) + ")")
        return selected


   
    def get_categories(self, paper_ids):

        url = "https://export.arxiv.org/api/query"
        
        params = {"id_list": ",".join(paper_ids), "max_results": len(paper_ids)}
        response = requests.get(url, params=params, timeout=60)
        time.sleep(self.delay)
        ns = {"atom": "http://www.w3.org/2005/Atom",
              "arxiv": "http://arxiv.org/schemas/atom"}
        root = ET.fromstring(response.text)
        categories = {}
        for entry in root.findall("atom:entry", ns):
            full_id = entry.find("atom:id", ns).text      
            paper_id = full_id.split("/abs/")[1].split("v")[0]
            primary = entry.find("arxiv:primary_category", ns).attrib["term"]
            categories[paper_id] = {"primary": primary, "area": broad_area(primary)}
        return categories


def broad_area(category):
    """
    cs.LG -> cs, 
    hep-th -> physics,
    astro-ph.GA -> 
    physics.
    """
    
    prefix = category.split(".")[0]
    if prefix in PHYSICS:
        return "physics"
    return prefix


def run():

    selector = PaperSelector(
        ids_file=config.DATA_DIR / "all_papers_w26.txt",
        raw_dir=config.RAW_DIR,
        seed=config.SEED,
        delay=config.DELAY,
    )

    selected = selector.select()
    categories = selector.get_categories(selected)
    with open(config.DATA_DIR / "categories.json", "w", encoding="utf-8") as f:
        json.dump(categories, f, indent=2)
    print("Selected", len(selected), "papers")
    return selected


if __name__ == "__main__":
    run()