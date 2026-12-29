# Regulations retrieval workflow

1. `ingestion/document_loader.py` extracts PDF pages.
2. `ingestion/preprocessing.py` removes running headers/page numbers and returns
   numbered clauses. Unnumbered articles and introductory prose are retained.
3. `ingestion/chunking.py` keeps short clauses intact and splits long bodies into
   overlapping token windows using the embedding model tokenizer. Every chunk
   includes the article title. The default limit of 384 includes special tokens;
   overlap is 32 body tokens. No chunk combines different clauses.
4. `embeddings/embedding_model.py` constructs the normalized CPU embedding model.
5. `retrieval/vector_store.py` writes chunks to Chroma with deterministic IDs and
   removes stale IDs for each source being indexed after the write succeeds.
   Supply all chunks for a source; a partial source input replaces that source.
   Other sources are retained. Indexing calls should run sequentially.
6. `retrieval/retriever.py` searches the resulting store.
7. `ingestion/indexing.py` exposes the complete workflow as `index_pdf()`.

The notebook runs these steps individually. Imports do not download models or
write a database. First use may download the tokenizer and embedding weights.

`config/settings.py` contains paths, model name, chunk budgets, and collection.
The new `fifa_regulations_clauses_v1` collection isolates this workflow from old
article/semantic experiments. Old collections are not deleted. Use a separate
collection when changing embedding models or vector dimensions.

Chunk metadata includes article/clause identifiers, local chunk index, token
count and body character offsets. Page/page_end identify the parent clause's
page range, not the exact subchunk page. Offsets exclude the repeated title.

Generation and evaluation modules remain placeholders.
