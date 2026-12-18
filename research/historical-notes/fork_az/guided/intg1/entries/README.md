# INTG1 intent-knowledge entries (builder)
What it does: for every unit in memory it keeps an ENTRY: fingerprint, defining examples (cube, 8 inputs), tested laws (17 string laws), nearest near-twin + difference, cluster id, concept name (from the names in the twin cluster), concept group word.
No LLM, no network. Same input gives the same bytes.

Run after every ingestion batch (new units that are verified standalone files):
1. `python edge_run.py`      run the 254-input edge battery + 17 laws on the new units (node --permission, read only, Idle). Writes edge_units.jsonl.
2. `python build.py`         makes data.pkl (codes per unit: 1863 probes + 254 edge; codes are first-appearance numbers so old codes never change).
3. In python: `st=pickle.load(state.pkl); st.ingest(batch)`  (entries/entries.py). Only the new classes are compared with everything, and old classes only against the new ones; old cluster ids never change (cluster = first earlier class that is a mutual strong twin).
4. `st.entries()` gives the entries; `st.digest()` is a hash of the whole state.
`prep2.py --e4` is the test: ingest in 3 batches and in 1 batch must give the same digest (it does: see e4.json).
Cost at 14.7k units / 10.3k behaviour classes: full build about 14 minutes on a busy PC (Idle priority); the compare step is quadratic in classes (a cheap 256-probe filter keeps it about 8x faster).
`diff_sentence()` makes the plain-words difference from real outputs (outs_run.py gets them from node, read only).
