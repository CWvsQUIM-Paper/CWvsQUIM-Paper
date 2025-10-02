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
path_to_testset = './../data/datasets/20250415-1445-testset-optimization.json'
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

    strategy = RetrieverEnum.QuIM
    api_url = "http://a100.rc.th-b.com:11434/v1"
    openai_api_key = "EMPTY"
    # api_url = "https://api.openai.com/v1"
    use_user_group = True

    retriever_args = {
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

    vectordb_args = {
        'database_name': strategy.value,
        'collection_name': 'rag',
        'embedding_function': 'mixedbread-ai/deepset-mxbai-embed-de-large-v1',
        'overwrite': True
    }

    # models = list_ollama_models(api_url)
    # llm_name = models[int(input(f"Select model: " + "\n".join([f"{i}: {model}" for i, model in enumerate(models)])))]
    llm_names = ["qwq", "deepseek-r1:70b", "phi4"]
    temperatures = [0.0, 0.6, 1.2]
    llm_temperatures = list(itertools.product(llm_names, temperatures))

    with open(path_to_documents, 'r', encoding='utf-8') as f:
        json_documents = json.load(f)['data']

    with open(path_to_testset, 'r', encoding='utf-8') as f:
        test_data = json.load(f)

    # Initialize RAGBot just once --> llm and temperature will be set in the loop
    result_meta_dir = {
        'rag-strat': strategy.value,
        'knowledge_base_file': path_to_documents,
        'use_user_group': use_user_group,
        'retriever_args': retriever_args.copy(),
        'vectordb_args': vectordb_args.copy(),
        'start_init': time.time()}
    rag_bot = RAGBot(llm=llm_temperatures[0][0],
                     temperature=llm_temperatures[0][1],
                     retriever_strategy=strategy,
                     document_list=json_documents,
                     use_user_group=use_user_group,
                     retriever_args=retriever_args,
                     vectordb_args=vectordb_args,
                     openai_base_url=api_url, )

    result_meta_dir['finished_init'] = time.time()
    end = result_meta_dir['finished_init']
    start = result_meta_dir['start_init']
    result_meta_dir['duration_init'] = round(end - start)

    db_paths = rag_bot.get_db_paths()
    for key, val in db_paths.items():
        if "sql" in key:
            shutil.copy2(val, os.path.join(path_to_output, f'{key}{os.path.splitext(val)[1]}'))

    # Start testing with different LLMs and temperatures
    for run_num, llm_temp in enumerate(llm_temperatures):
        logger.info(f"STARTING {run_num + 1}. PARAMETER RUN")

        llm_name = llm_temp[0]
        temperature = llm_temp[1]
        curr_test_data = copy.deepcopy(test_data)
        # result_dir = {'rag-strat': strategy.value, 'api_url': api_url, 'llm': llm_name, 'retriever_args': retriever_args,
        #              'vectordb_args': vectordb_args, 'start_init': time.time()}

        rag_bot.temperature = temperature
        rag_bot.llm = llm_name

        result_dir = copy.deepcopy(result_meta_dir)
        result_dir['llm'] = llm_name
        result_dir['temperature'] = temperature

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

        with open(os.path.join(path_to_output, f'results-{run_num}.json'), 'w', encoding='utf-8') as f:
            json.dump(result_dir, f, ensure_ascii=False, indent=4)

        logger.info(f"FINISHED AND SAVED {run_num + 1}. PARAMETER RUN\n")
    logger.info("FINISHED ALL PARAMETER RUNS")
