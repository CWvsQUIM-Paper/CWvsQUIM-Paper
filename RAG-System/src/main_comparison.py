import json
import os
import itertools
import shutil

import requests
import time
import copy
import logging

logger = logging.getLogger(__name__)

from core import RetrieverEnum
from ragbot import RAGBot
from core.logging_config import setup_logging

path_to_documents = './../data/datasets/20250415-1244-chunks-with_faq-complete_documents.json'
path_to_testset = './../data/datasets/20250625-1600-testset-comparison.json'
path_to_output = f'./../data/output/{time.strftime("%Y%m%d-%H%M")}-output/'
path_to_logging = os.path.join(path_to_output, 'log.log')


def list_ollama_models(base_url):
    try:
        response = requests.get(f"{base_url}/models")
        response.raise_for_status()
        print(response.json())
        models = [model['id'] for model in response.json().get("data", []) if model.get('id', False)]
        print("Modelle erfolgreich abgerufen!", len(models))
        return models
    except requests.exceptions.RequestException as e:
        print(f"Fehler beim Abrufen der Modelle: {e}")


if __name__ == '__main__':
    setup_logging(log_file=path_to_logging)

    api_url = "http://a100.rc.th-b.com:11434/v1"
    openai_api_key = "EMPTY"
    # api_url = "https://api.openai.com/v1"
    use_user_group = True

    # CW
    strategy_cw = RetrieverEnum.CONTEXT_WINDOW
    retriever_args_cw = {
        "minimum_chunk_size": 100,
        "chunk_overlap": 0,
        "skip_split": False,
        "only_use_metadata": {},
        "exclude_metadata": {},
        "key_word_document_text": "prepared_markdown",
        "key_word_document_id": "document_id",
        "key_word_document_url": "sourceURL",
        "encoding_name": "gpt2",
        "chunk_size": 128,
        "context_window_size": 2,
        "k": 4
    }

    vectordb_args_cw = {
        'database_name': strategy_cw.value,
        'collection_name': 'rag',
        'embedding_function': 'mixedbread-ai/deepset-mxbai-embed-de-large-v1',
        'overwrite': True
    }

    # QUIM
    strategy_quim = RetrieverEnum.QuIM
    retriever_args_quim = {
        "max_character_per_chunk": 1675,
        "min_character_per_chunk": 450,
        "key_word_document_text": "prepared_markdown",
        "key_word_document_id": "document_id",
        "key_word_document_url": "sourceURL",
        "max_retries_per_question": 3,
        "random_state": 42,
        "temperature": 1.0,
        "openai_api_key": openai_api_key,
        "openai_base_url": api_url,
        "k_prototypes": 2,
        "k_chunks_per_prototype": 3,
        "llm": "deepseek-r1:70b",
        "num_questions": 3,
        "num_prototypes": 500
    }

    vectordb_args_quim = {
        'database_name': strategy_quim.value,
        'collection_name': 'rag',
        'embedding_function': 'mixedbread-ai/deepset-mxbai-embed-de-large-v1',
        'overwrite': True
    }

    # Define Testruns
    llm = "phi4"
    temperature = 0.0
    testruns = [
        {"output_name": "CW_1", "retriever_args": retriever_args_cw, "vectordb_args": vectordb_args_cw,
         "strategy": strategy_cw, },
        {"output_name": "CW_2", "retriever_args": retriever_args_cw, "vectordb_args": vectordb_args_cw,
         "strategy": strategy_cw, },
        {"output_name": "CW_3", "retriever_args": retriever_args_cw, "vectordb_args": vectordb_args_cw,
         "strategy": strategy_cw, },
        {"output_name": "QUIM_1", "retriever_args": retriever_args_quim, "vectordb_args": vectordb_args_quim,
         "strategy": strategy_quim, },
        {"output_name": "QUIM_2", "retriever_args": retriever_args_quim, "vectordb_args": vectordb_args_quim,
         "strategy": strategy_quim, },
        {"output_name": "QUIM_3", "retriever_args": retriever_args_quim, "vectordb_args": vectordb_args_quim,
         "strategy": strategy_quim, },
    ]

    with open(path_to_documents, 'r', encoding='utf-8') as f:
        json_documents = json.load(f)['data']

    with open(path_to_testset, 'r', encoding='utf-8') as f:
        test_data = json.load(f)

    # Start testing with different LLMs and temperatures
    for run_num, config in enumerate(testruns):
        logger.info(f"STARTING {run_num + 1}. PARAMETER RUN")

        curr_test_data = test_data.copy()
        strategy = config["strategy"]
        retriever_args = config["retriever_args"].copy()
        vectordb_args = config["vectordb_args"].copy()
        output_name = config["output_name"]
        vectordb_args["database_name"] += f"-{output_name}"

        # Initialize RAGBot
        result_dir = {
            'rag-strat': strategy.value,
            'knowledge_base_file': path_to_documents,
            'use_user_group': use_user_group,
            'retriever_args': retriever_args.copy(),
            'vectordb_args': vectordb_args.copy(),
            'start_init': time.time(),
            'llm': llm,
            'temperature': temperature,}

        rag_bot = RAGBot(llm=llm,
                         temperature=temperature,
                         retriever_strategy=strategy,
                         document_list=json_documents,
                         use_user_group=use_user_group,
                         retriever_args=retriever_args,
                         vectordb_args=vectordb_args,
                         openai_base_url=api_url, )

        result_dir['finished_init'] = time.time()
        end = result_dir['finished_init']
        start = result_dir['start_init']
        result_dir['duration_init'] = round(end - start)

        db_paths = rag_bot.get_db_paths()
        for key, val in db_paths.items():
            if "sql" in key:
                shutil.copy2(val, os.path.join(path_to_output, f'{key}{os.path.splitext(val)[1]}'))

        result_dir['start_testing'] = time.time()
        for d in curr_test_data:
            t_start_gen = time.time()
            d['rag_answer'] = rag_bot.call_chat(d['user_message']).content
            t_finished_gen = time.time()
            t_start_ret = time.time()
            d['retrieved_docs'] = rag_bot.get_relevant_documents(d['user_message'])
            t_finished_ret = time.time()
            d['time_retrieval'] = t_finished_ret - t_start_ret
            d['time_end_to_end'] = t_finished_gen - t_start_gen

        result_dir['finished_testing'] = time.time()
        result_dir['duration_testing'] = round(result_dir['finished_testing'] - result_dir['start_testing'])
        result_dir['results'] = curr_test_data

        with open(os.path.join(path_to_output, f'{output_name}-results.json'), 'w', encoding='utf-8') as f:
            json.dump(result_dir, f, ensure_ascii=False, indent=4)

        logger.info(f"FINISHED AND SAVED {run_num + 1}. PARAMETER RUN\n")
    logger.info("FINISHED ALL PARAMETER RUNS")
