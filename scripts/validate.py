"""Validate repository text and local Markdown targets without network access."""
import ast, json, re, subprocess
from pathlib import Path
from urllib.parse import unquote
from xml.etree import ElementTree
import yaml

root = Path.cwd().resolve()
count = 0
for p in sorted(Path(".").rglob("*")):
    if not p.is_file() or any(x in p.parts for x in (".git",".terraform",".venv","node_modules","__pycache__","reports")):
        continue
    if p.suffix in (".yaml",".yml"):
        list(yaml.safe_load_all(p.read_text()))
    elif p.suffix == ".json":
        json.loads(p.read_text())
    elif p.suffix == ".svg":
        ElementTree.parse(p)
    elif p.suffix == ".sh":
        subprocess.run(["bash","-n",str(p)],check=True)
    elif p.suffix == ".py":
        ast.parse(p.read_text())
    elif p.suffix == ".md":
        text = p.read_text()
        assert text.strip() and text.count("```")%2 == 0, p
        for ref in re.findall(r"\]\(([^ )]+)\)", text):
            if ref.startswith(("https://","http://","#","mailto:")):
                continue
            target = (p.parent / unquote(ref.split("#")[0])).resolve()
            assert target.is_relative_to(root) and target.exists(), (p,ref)
    count += 1
print(f"{count} files inspected")
