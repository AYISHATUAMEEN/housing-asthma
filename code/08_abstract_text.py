#!/usr/bin/env python3
"""08_abstract_text.py - plain-text abstract (paper/abstract_plain.txt) from the LaTeX abstract and numbers.tex, for submission forms."""
import os, re, json
import samples as S
P = os.path.join(S.ROOT, "paper")
M = json.load(open(os.path.join(P, "stats.json")))
tex = open(os.path.join(P, "housing_asthma_article.tex")).read()
a = re.search(r"\\textit\{Abstract\}---(.*?)\}\n\n\\vspace", tex, re.S).group(1)
a = re.sub(r"\\([A-Za-z]+)\{\}", lambda m: M.get(m.group(1), m.group(0)), a)
a = re.sub(r"\\([A-Za-z]+)", lambda m: M.get(m.group(1), m.group(0)), a)
a = a.replace("$-$", "-").replace("\\%", "%").replace("$p$", "p").replace("$", "").replace("~", " ").replace("--", "-")
a = re.sub(r"\s+", " ", a).strip()
open(os.path.join(P, "abstract_plain.txt"), "w").write(a + "\n")
print(a); print(len(a.split()), "words")
