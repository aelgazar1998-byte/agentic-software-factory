# Scores the golden questions over 4 retrieval pipelines: BM25 raw, +context (title indexed too),
# +fusion (RRF k=60 over both BM25 rankings), +rerank (term overlap on the fusion top 5).
# Run: python3 eval.py   (from this folder; needs docs/ and golden.txt)
import glob, math, os, re, sys

K1, B, RRF_K, TOP = 1.5, 0.75, 60.0, 5
STOP = set(("a an and are as at be but by for from has have how i in is it its me my no not "
            "of on or so that the this to was what when where which who why will with you "
            "your do does did can if then than there their").split())

def words(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]

def load_docs(folder):
    docs = {}
    for path in sorted(glob.glob(os.path.join(folder, "*"))):
        if not os.path.isfile(path):
            continue
        lines = open(path, encoding="utf-8").read().splitlines()
        title = lines[0].strip() if lines else os.path.basename(path)
        docs[os.path.basename(path)] = (title, "\n".join(lines[1:]).strip())
    return docs

def load_golden(path):
    rows = []
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        if "|" not in line:
            print("golden.txt: bad line: %s" % line[:40])
            sys.exit(2)
        q, want = line.split("|", 1)
        rows.append((q.strip(), want.strip()))
    return rows


class BM25:
    """Okapi BM25 over prebuilt texts; rank(query) sorts by score, ties by name."""

    def __init__(self, texts):
        self.docs = {n: words(t) for n, t in texts.items()}
        self.avg = sum(len(ws) for ws in self.docs.values()) / len(self.docs)
        self.df = {}
        for ws in self.docs.values():
            for w in set(ws):
                self.df[w] = self.df.get(w, 0) + 1

    def score(self, query, name):
        ws, s = self.docs[name], 0.0
        norm = K1 * (1 - B + B * len(ws) / self.avg)
        for w in words(query):
            tf = ws.count(w)
            if tf == 0 or w not in self.df:
                continue
            idf = math.log((len(self.docs) - self.df[w] + 0.5) / (self.df[w] + 0.5) + 1)
            s += idf * tf * (K1 + 1) / (tf + norm)
        return s

    def rank(self, query):
        scored = {n: self.score(query, n) for n in self.docs}
        return sorted((n for n in scored if scored[n] > 0.0),
                      key=lambda n: (-scored[n], n))

def rrf(rankings, names):
    score = {n: 0.0 for n in names}
    for ranking in rankings:
        for i, n in enumerate(ranking):
            score[n] += 1.0 / (RRF_K + i + 1)
    return sorted(names, key=lambda n: (-score[n], n))

def rerank(query, docs, ranking):
    q = set(words(query))
    full = lambda n: docs[n][0] + " " + docs[n][1]
    head = sorted(ranking[:TOP], key=lambda n: -len(q & set(words(full(n)))))
    return head + ranking[TOP:]

def main():
    if not os.path.isdir("docs"):
        print("missing: docs/"); return 2
    if not os.path.isfile("golden.txt"):
        print("missing: golden.txt"); return 2
    docs = load_docs("docs")
    if not docs:
        print("missing: files in docs/"); return 2
    golden = load_golden("golden.txt")
    if not golden:
        print("golden.txt: no questions"); return 2
    for q, want in golden:
        if want not in docs:
            print("golden: no docs/%s" % want); return 2
    bodies = {n: d[1] for n, d in docs.items()}
    fulls = {n: d[0] + "\n" + d[1] for n, d in docs.items()}
    raw, ctx = BM25(bodies), BM25(fulls)
    names = sorted(docs)
    fusion = lambda q: rrf([raw.rank(q), ctx.rank(q)], names)
    pipes = (
        ("raw    ", lambda q: raw.rank(q)),
        ("+context", lambda q: ctx.rank(q)),
        ("+fusion ", fusion),
        ("+rerank ", lambda q: rerank(q, docs, fusion(q))),
    )
    missed = []
    for label, fn in pipes:
        hits = 0
        for q, want in golden:
            ranking = fn(q)
            got = ranking[0] if ranking else "(none)"
            if got == want:
                hits += 1
            else:
                missed.append("%s missed: %s (want %s, got %s)" % (label.strip(), q, want, got))
        print("%s %d/%d" % (label, hits, len(golden)))
    for line in missed:
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
