import json
import time


from ragbot import RAGBot
from core import RetrieverEnum
from core.logging_config import setup_logging

path_to_logging = f'./../data/output/{time.strftime("%Y%m%d-%H%M")}-output/log.log'
llm = "phi4"
temperature = 0.0
strategy = RetrieverEnum.QuIM
path_to_documents = './../data/datasets/20250415-1244-chunks-with_faq-complete_documents.json'
openai_base_url = "http://a100.rc.th-b.com:11434/v1"
retriever_args = {
        "max_character_per_chunk": 1675,
        "min_character_per_chunk": 450,
        "key_word_document_text": "prepared_markdown",
        "key_word_document_id": "document_id",
        "key_word_document_url": "sourceURL",
        "max_retries_per_question": 3,
        "random_state": 42,
        "temperature": 1.0,
        "openai_api_key": "EMPTY",
        "openai_base_url": openai_base_url,
        "k_prototypes": 2,
        "k_chunks_per_prototype": 3,
        "llm": "deepseek-r1:70b",
        "num_questions": 3,
        "num_prototypes": 500 #500
    }
vectordb_args = {
        'database_name': strategy.value,
        'collection_name': 'rag',
        'embedding_function': 'mixedbread-ai/deepset-mxbai-embed-de-large-v1',
        'use_existing_databases': True
    }

def create_ragbot(llm, temperature, strategy, json_documents, retriever_args, vectordb_args, openai_base_url):
    ragbot = RAGBot(llm=llm,
           temperature=temperature,
           retriever_strategy=strategy,
           document_list=json_documents,
           retriever_args=retriever_args,
           vectordb_args=vectordb_args,
           openai_base_url=openai_base_url, )
    return ragbot


ragbot = None
started_at = None
estimated_duration = 60*60*5


def get_ragbot():
    global ragbot, started_at
    setup_logging(log_file=path_to_logging)

    if ragbot is not None:
        return ragbot

    if started_at is not None:
        return None

    with open(path_to_documents, 'r', encoding='utf-8') as f:
        json_documents = json.load(f)['data'][:3]
    started_at = time.time()
    ragbot = create_ragbot(llm, temperature, strategy, json_documents, retriever_args, vectordb_args, openai_base_url)
    started_at = time.time()
    return ragbot

def get_initialization_status():
    global started_at, ragbot, estimated_duration

    if ragbot is not None:
        return 2, 0

    if started_at is None:
        return 0, estimated_duration

    elapsed = time.time() - started_at
    remaining = max(0, int(estimated_duration - elapsed))
    return 1, remaining