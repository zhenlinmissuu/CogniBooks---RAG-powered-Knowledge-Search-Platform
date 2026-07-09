import os
import json
from elasticsearch import Elasticsearch, helpers
from langchain_text_splitters import RecursiveCharacterTextSplitter

chunking_role = RecursiveCharacterTextSplitter(
    separators = ["\n\n", "\n", ".", " ", ""],
    chunk_size = 800,
    chunk_overlap = 100,
)

def chunk_book(book_name, text):
    chunks = chunking_role.split_text(text)
    data = []
    for idx, content in enumerate(chunks, start=1):
        book_json = {
            "book_name": book_name,
            "chunk_id": f"{book_name}_{idx}",
            "sequence_number": idx,
            "content": content
        }
        data.append(book_json)
    return data

def create_index(es, index_name):
    mapping = {
        "properties": {
            "book_name": {"type": "keyword"},
            "chunk_id": {"type": "keyword"},
            "sequence_number": {"type": "integer"},
            "content": {"type": "text"}
        }
    }
    if es.indices.exists(index=index_name):
        es.indices.delete(index=index_name)
    es.indices.create(index=index_name, mappings=mapping)

def main_etl():
    es_host = os.getenv("ELASTICSEARCH_URL", "http://localhost:9200")
    if "elasticsearch" in es_host and not os.path.exists("/.dockerenv"):
        es_host = "http://localhost:9200"
        
    index_name = "book_chunks"
    input_dir = "data/cleaned"
    output_dir = "data/indexed_json"
    
    os.makedirs(output_dir, exist_ok=True)
    
    es = Elasticsearch(es_host)
    if not es.ping():
        print("Cannot connect to Elasticsearch")
        return
        
    create_index(es, index_name)

    books = os.listdir(input_dir)
    all_actions = []

    for book in books:
        path_in = os.path.join(input_dir, book)
        book_name = os.path.splitext(book)[0]

        try:
            with open(path_in, "r", encoding="utf-8") as file:
                text = file.read()
        except UnicodeDecodeError:
            with open(path_in, "r", encoding="iso-8859-1") as file:
                text = file.read()

        book_data = chunk_book(book_name, text)
        path_out = os.path.join(output_dir, book.replace(".txt", "_chunk.json"))

        with open(path_out, "w", encoding="utf-8") as f:
            json.dump(book_data, f, ensure_ascii = False, indent=4)

        for chunk in book_data:
            all_actions.append({
                "_index": index_name,
                "_id": chunk["chunk_id"],
                "_source": chunk
            })

    if all_actions:
        success, failed = helpers.bulk(es, all_actions)
        print(f"Successfully indexed {success} chunks. Failed: {failed}")

if __name__ == "__main__":
    main_etl()
