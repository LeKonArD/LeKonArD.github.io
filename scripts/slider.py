"""Data for the research-statement slider: GPT-2 byte-level BPE tokens and idf weights."""
import hashlib
import json
import math
import re
from pathlib import Path

from tqdm import tqdm

WORD = re.compile(r"[^\W_]+(?:['’-][^\W_]+)*")
IDF_CORPUS_LABEL = "the 20 Newsgroups corpus ({n:,} documents)"


def gpt2_byte_to_unicode():
    printable = list(range(ord("!"), ord("~") + 1)) + list(range(ord("¡"), ord("¬") + 1)) + list(range(ord("®"), ord("ÿ") + 1))
    codes, extra = printable[:], 0
    for b in range(256):
        if b not in printable:
            printable.append(b)
            codes.append(256 + extra)
            extra += 1
    return dict(zip(printable, map(chr, codes)))


def gpt2_tokens(text):
    import tiktoken
    enc, b2u = tiktoken.get_encoding("gpt2"), gpt2_byte_to_unicode()
    return [["".join(b2u[b] for b in enc.decode_single_token_bytes(i)), i] for i in enc.encode(text)]


def document_frequencies(docs, vocab):
    df = dict.fromkeys(vocab, 0)
    for doc in tqdm(docs, desc="idf documents"):
        for w in vocab & set(WORD.findall(doc.lower())):
            df[w] += 1
    return df


def compute_idf(text):
    from sklearn.datasets import fetch_20newsgroups
    docs = fetch_20newsgroups(subset="all", remove=("headers", "footers", "quotes")).data
    df = document_frequencies(docs, set(WORD.findall(text.lower())))
    n = len(docs)
    return {"n": n, "idf": {w: round(math.log((1 + n) / (1 + c)) + 1, 3) for w, c in sorted(df.items())}}


def text_hash(text):
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def cached_idf(text, cache_path: Path):
    if cache_path.exists():
        cache = json.loads(cache_path.read_text())
        if cache.get("text_hash") == text_hash(text):
            return cache
    cache = {"text_hash": text_hash(text), **compute_idf(text)}
    cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=1))
    return cache


def slider_data(text, cache_path: Path):
    idf = cached_idf(text, cache_path)
    return {"text": text, "bpe": gpt2_tokens(text), "idf": idf["idf"],
            "idf_corpus": IDF_CORPUS_LABEL.format(n=idf["n"])}
