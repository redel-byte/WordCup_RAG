# Regulations retrieval modules

- `config/settings.py`: PDF/storage paths, embedding defaults, selected page range.
- `ingestion/document_loader.py`: raw PDF page extraction.
- `ingestion/preprocessing.py`: whitespace cleanup, page furniture removal, article splitting.
- `embeddings/embedding_model.py`: explicit CPU embedding model construction.
- `retrieval/vector_store.py`: embed documents and persist them in Chroma.
- `retrieval/retriever.py`: similarity search.
- `ingestion/indexing.py`: optional end-to-end `index_pdf()` entry point.

The notebook runs these functions step by step for inspection. Importing modules
does not download an embedding model or write a vector database. The first call
to `create_embeddings()` may download the configured model.

The current workflow indexes whole articles. `ingestion/chunking.py` is reserved
for future token-aware splitting; long articles can exceed the embedding model's
input limit. Repeated indexing appends documents, matching the original notebook.
Use a separate collection/directory when changing models or comparing runs.

Generation, evaluation, and RAG pipeline files remain placeholders until those
features are implemented.
