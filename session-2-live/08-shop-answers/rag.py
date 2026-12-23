# rag.py -- cuts the files into chunks and searches them (BM25, Python only)
#   python3 rag.py count             how many chunks, and 3 examples
#   python3 rag.py search FILE       top 3 chunks for the question in FILE
import glob, math, os, re, sys

K1, B, TOP = 1.5, 0.75, 3
STOP = set(("a an and are as at be but by for from has have how i in is it its me my no not "
            "of on or so that the this to was what when where which who why will with you "
            "your do does did can if then than there their").split())

def words(text):
    found = re.findall(r"[a-z0-9]+", text.lower())
    found = [w for w in found if w not in STOP]
    # "boxes" and "box" count as the same word
    return [re.sub(r"(?<=x)es$|(?<=[a-rt-z])s$", "", w) for w in found]

def chunks():
    """One chunk per sentence; the first line of a file is its title."""
    out = []
    for path in sorted(glob.glob("docs/*.txt")):
        for line in open(path, encoding="utf-8").read().splitlines()[1:]:
            for part in re.split(r"(?<=[.!?])\s+", line.strip()):
                if part:
                    out.append((os.path.basename(path), part))
    return out

def search(question):
    all_chunks = chunks()
    docs = [words(text) for _, text in all_chunks]
    avg = sum(len(d) for d in docs) / len(docs)
    scored = []
    for (name, text), d in zip(all_chunks, docs):
        score = 0.0
        for w in set(words(question)):
            tf = d.count(w)
            if tf:
                df = sum(1 for other in docs if w in other)
                idf = math.log((len(docs) - df + 0.5) / (df + 0.5) + 1)
                score += idf * tf * (K1 + 1) / (tf + K1 * (1 - B + B * len(d) / avg))
        if score > 0:
            scored.append((score, name, text))
    scored.sort(key=lambda s: (-s[0], s[1]))
    return scored[:TOP]

if __name__ == "__main__":
    if sys.argv[1] == "count":
        c = chunks()
        print("%d files were cut into %d chunks." % (len({n for n, _ in c}), len(c)))
        print()
        print("3 examples:")
        for want in ("refunds.txt", "shipping.txt", "sharpening.txt"):
            name, text = next(x for x in c if x[0] == want)
            print("  [%s]\n    %s" % (name, text))
    else:
        for score, name, text in search(open(sys.argv[2], encoding="utf-8").read()):
            print("%5.2f  [%s]\n       %s" % (score, name, text))
