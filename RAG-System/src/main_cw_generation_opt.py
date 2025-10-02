import json
import os
import itertools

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

    strategy = RetrieverEnum.CONTEXT_WINDOW
    api_url = "http://a100.rc.th-b.com:11434/v1"
    # api_url = "https://api.openai.com/v1"
    use_user_group = True

    retriever_args = {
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
        json_documents = json.load(f)

    with open(path_to_testset, 'r', encoding='utf-8') as f:
        test_data = json.load(f)

    for run_num, llm_temp in enumerate(llm_temperatures):
        logger.info(f"STARTING {run_num + 1}. PARAMETER RUN")

        llm_name = llm_temp[0]
        temperature = llm_temp[1]
        curr_test_data = copy.deepcopy(test_data)
        # result_dir = {'rag-strat': strategy.value, 'api_url': api_url, 'llm': llm_name, 'retriever_args': retriever_args,
        #              'vectordb_args': vectordb_args, 'start_init': time.time()}
        result_dir = {
            'llm': llm_name,
            'temperature': temperature,
            'rag-strat': strategy.value,
            'knowledge_base_file': path_to_documents,
            'use_user_group': use_user_group,
            'retriever_args': retriever_args,
            'vectordb_args': vectordb_args,
            'start_init': time.time()}
        vectordb_args['database_name'] = strategy.value + f"-{run_num}"

        rag_bot = RAGBot(llm=llm_name,
                         temperature=temperature,
                         retriever_strategy=strategy,
                         document_list=json_documents['data'],
                         use_user_group=use_user_group,
                         retriever_args=retriever_args,
                         vectordb_args=vectordb_args,
                         openai_base_url=api_url, )

        result_dir['finished_init'] = time.time()
        end = result_dir['finished_init']
        start = result_dir['start_init']
        result_dir['duration_init'] = round(end - start)

        result_dir['start_retrieval'] = time.time()
        for d in curr_test_data:
            t1 = time.time()
            d['rag_answer'] = rag_bot.call_chat(d['user_message']).content
            t2 = time.time()
            d['retrieved_docs'] = rag_bot.get_relevant_documents(d['user_message'])
            t3 = time.time()
            d['time_retrieval'] = t3 - t2
            d['time_end_to_end'] = t2 - t1

        result_dir['finished_retrieval'] = time.time()
        result_dir['duration_retrieval'] = round(result_dir['finished_retrieval'] - result_dir['start_retrieval'])
        result_dir['results'] = curr_test_data

        with open(os.path.join(path_to_output, f'results-{run_num}.json'), 'w', encoding='utf-8') as f:
            json.dump(result_dir, f, ensure_ascii=False, indent=4)

        logger.info(f"FINISHED AND SAVED {run_num + 1}. PARAMETER RUN\n")
    logger.info("FINISHED ALL PARAMETER RUNS")
