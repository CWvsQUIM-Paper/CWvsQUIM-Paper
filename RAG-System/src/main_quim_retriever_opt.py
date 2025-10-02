import json
import os
import shutil
from itertools import product

from dotenv import load_dotenv

import requests
import time
import copy
import logging

logger = logging.getLogger(__name__)
#load_dotenv()

#openai_api_key = os.getenv('OPENAI_API_KEY')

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
    openai_api_key="EMPTY"
    #api_url = "https://api.openai.com/v1"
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
    }
    llm = ["qwq", "deepseek-r1:70b", "phi4"]
    num_questions = [3, 10]
    num_prototypes = [50, 500]

    combinations = product(llm, num_questions, num_prototypes)
    retriever_args_list = []
    for l, n_q, n_p in combinations:
        args = copy.deepcopy(retriever_args)
        args["llm"] = l
        args["num_questions"] = n_q
        args["num_prototypes"] = n_p
        retriever_args_list.append(args)

    vectordb_args = {
        'database_name': strategy.value,
        'collection_name': 'rag',
        'embedding_function': 'mixedbread-ai/deepset-mxbai-embed-de-large-v1',
        'overwrite': True
    }

    with open(path_to_documents, 'r', encoding='utf-8') as f:
        json_documents = json.load(f)['data']

    with open(path_to_testset, 'r', encoding='utf-8') as f:
        test_data = json.load(f)

    llm_name = "phi4"
    temperature = 0

    for run_num, retriever_args in enumerate(retriever_args_list):
        logger.info(f"STARTING {run_num+1}. PARAMETER RUN")
        curr_test_data = copy.deepcopy(test_data)

        result_dir = {
            'llm': llm_name,
            'temperature': temperature,
            'rag-strat': strategy.value,
            'knowledge_base_file': path_to_documents,
            'use_user_group': use_user_group,
            'retriever_args': retriever_args.copy(),
            'vectordb_args': vectordb_args.copy(),
            'start_init': time.time()}
        vectordb_args['database_name'] = strategy.value + f"-{run_num}"

        rag_bot = RAGBot(llm=llm_name,
                         temperature=temperature,
                         retriever_strategy=strategy,
                         document_list=json_documents,
                         use_user_group=use_user_group,
                         retriever_args=retriever_args,
                         vectordb_args=vectordb_args,
                         openai_base_url=api_url,
                         openai_api_key=openai_api_key,)

        result_dir['finished_init'] = time.time()
        end = result_dir['finished_init']
        start = result_dir['start_init']
        result_dir['duration_init'] = round(end - start)

        db_paths = rag_bot.get_db_paths()
        for key, val in db_paths.items():
            if "sql" in key:
                shutil.copy2(val, os.path.join(path_to_output, f'{key}-{run_num}{os.path.splitext(val)[1]}'))

        result_dir['start_retrieval'] = time.time()
        for d in curr_test_data:
            t1 = time.time()
            #d['rag_answer'] = rag_bot.call_chat(d['user_message']).content
            t2 = time.time()
            d['retrieved_docs'] = rag_bot.get_relevant_documents(d['user_message'])
            t3 = time.time()
            d['time_retrieval'] = t3 - t2
            #d['time_end_to_end'] = t2 - t1

        result_dir['finished_retrieval'] = time.time()
        result_dir['duration_retrieval'] = round(result_dir['finished_retrieval'] - result_dir['start_retrieval'])
        result_dir['results'] = curr_test_data

        with open(os.path.join(path_to_output, f'results-{run_num}.json'), 'w', encoding='utf-8') as f:
            json.dump(result_dir, f, ensure_ascii=False, indent=4)
        logger.info(f"FINISHED AND SAVED {run_num + 1}. PARAMETER RUN\n")
    logger.info("FINISHED ALL RUNS")
