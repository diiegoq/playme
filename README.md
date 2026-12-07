# songzy 2.0

generate weekly playlist recommendations from your last.fm listening history. 

input a seed song you've been playing lately, get back similar songs to build a playlist around.

## recommendations

recommendations are based on a 30 min window for a seed song. similar songs are computed as: (1) raw co-occurrence, (2) cosine similarity, (3) word2vec.

## stack

- Python 3.12+, dependencies managed with `uv`
- pandas, numpy, gensim (Word2Vec)
- Listening history from [LastFM Data Export](https://lastfm.ghan.nl/export/)

## run

```bash
uv sync
uv run python src\playme\main.py
```