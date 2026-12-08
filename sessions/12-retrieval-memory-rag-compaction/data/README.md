PRACTICE DATA - invented for training.

Everything in this folder is invented for the session 12 exercises and models no
real store, person or product. Cedarhome Supply, its KB-4xx articles, the toy
vector table, the eval set and the long trace log are all made up so the
retrieval ideas can be measured on a small, fixed corpus.

- kb/            the practice knowledge base: 12 short articles (KB-401 to KB-412)
- mini_vectors.tsv  the toy "embedding model": one 10-dimension vector per known
                    word; words that share a dimension mean similar things. A real
                    embedding model learns a table like this from millions of
                    texts; this one is written by hand so you can read every entry.
- eval_set.tsv   the eval set: 8 questions, each with the one article that answers
                    it (the ground truth). This is authored, not computed - it is
                    the part of an eval you write yourself.
- long_trace.log a practice agent trace, long enough to truncate and to retrieve
                    the middle back by id.
