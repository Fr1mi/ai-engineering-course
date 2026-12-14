"""Сравнение с отдельной генерацией, без перезаписи рабочего индекса."""
from contextlib import closing
from pathlib import Path
from shutil import copy2
from tempfile import TemporaryDirectory

import corpus_loader as corpus
import generate_corpus as generate
import ingestion
import vector_store as store
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer


def main():
    with TemporaryDirectory() as tmp:
        data = Path(tmp)
        for src in (Path(__file__).resolve().parent / "sample_generation/parsed").glob("EXT-*.json"):
            copy2(src, data / src.name)
        generate.GENERATED_DIR = Path(__file__).resolve().parent / "sample_generation"
        generate.CORPUS_DIR = corpus.CORPUS_DIR = data
        generate.rebuild()
        records = corpus.load_records()
        print("Документов", len(corpus.load_documents()), "записей", len(records))
        text = "\n".join(r["text"] for r in records).casefold()
        for q in store.QUESTIONS:
            if q["in_corpus"] and q["must_contain"].casefold() not in text:
                print("Нет точной фразы", q["id"], q["must_contain"])
        with closing(QdrantClient(":memory:")) as client:
            ingestion.MANIFEST_PATH = data / "index.manifest"
            model = SentenceTransformer(ingestion.MODEL_NAME)
            manifest, chunks = ingestion.build_index(client, model)
            print("Фрагментов",len(chunks))
            store.check_questions(client, model, manifest["alias"])
            store.baseline_whole_documents(model)
            store.threshold_report(client, model, manifest["alias"])


if __name__ == "__main__":
    main()
