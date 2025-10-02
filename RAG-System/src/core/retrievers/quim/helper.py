import json
import logging
import sqlite3

import numpy as np

logger = logging.getLogger(__name__)

import re
from operator import itemgetter

from langchain_core.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate
from langchain_core.runnables import RunnableLambda, RunnableMap
from pydantic import SecretStr
from langchain_text_splitters import MarkdownHeaderTextSplitter
from langchain_openai import ChatOpenAI
from langchain_core.embeddings import Embeddings
from sklearn.cluster import KMeans
from ...ressource_loader import DatabaseConnector, read_text_from_ressource, TemplateFiles


def check_params(connector, max_character_per_chunk, min_character_per_chunk, skip_split, only_use_metadata,
                 exclude_metadata, key_word_document_text, key_word_document_id, key_word_document_url, num_questions,
                 max_retries_per_question, embedding_function, num_prototypes, random_state, llm, temperature,
                 openai_api_key, openai_base_url, k_prototypes, k_chunks_per_prototype):
    pre_err_txt = "Found parameter error in retriever args during preparing creation of QUIM-Retriever: "
    assert isinstance(connector, DatabaseConnector), "connector must be of Type DatabaseConnector"
    assert isinstance(max_character_per_chunk,
                      int) and max_character_per_chunk > 0, pre_err_txt + "max_character_per_chunk must be a positive int"
    assert isinstance(min_character_per_chunk,
                      int) and min_character_per_chunk >= 0, pre_err_txt + "min_character_per_chunk must be a int >= 0"
    assert isinstance(skip_split, bool), pre_err_txt + "skip_split must be a bool"
    if only_use_metadata is None:
        only_use_metadata = dict()
    assert isinstance(only_use_metadata, dict), pre_err_txt + "only_use_metadata must be a dict or None"
    if exclude_metadata is None:
        exclude_metadata = dict()
    assert isinstance(exclude_metadata, dict), pre_err_txt + "exclude_metadata must be a dict or None"
    assert isinstance(key_word_document_text, str), pre_err_txt + "key_word_document_text must be a str"
    assert isinstance(key_word_document_id, str), pre_err_txt + "key_word_document_id must be a str"
    assert isinstance(key_word_document_url, str), "key_word_document_url must be a str"
    assert isinstance(num_questions, int) and num_questions > 0, pre_err_txt + "num_questions must be a positive int"
    assert isinstance(max_retries_per_question,
                      int) and max_retries_per_question > 0, pre_err_txt + "max_retries_per_question must be a positive int"
    assert isinstance(embedding_function, (str, Embeddings)), pre_err_txt + "embedding_function must be a str"
    assert isinstance(num_prototypes, int) and num_prototypes > 0, pre_err_txt + "num_prototypes must be a positive int"
    assert isinstance(random_state, int), pre_err_txt + "random_state must be an int"
    assert isinstance(llm, (str, ChatOpenAI)), pre_err_txt + "llm must be an str or ChatOpenAI"
    assert isinstance(temperature, float) and 0 <= temperature <= 2, pre_err_txt + "temperature must be an flot (0-2)"
    assert isinstance(openai_api_key, (str, SecretStr)), pre_err_txt + "openai_api_key must be an str or SecretStr"
    assert isinstance(openai_base_url, str), pre_err_txt + "openai_base_url must be a str"
    assert isinstance(k_prototypes, int) and k_prototypes > 0, pre_err_txt + "k_prototypes must be a positive int"
    assert isinstance(k_chunks_per_prototype,
                      int) and k_chunks_per_prototype > 0, pre_err_txt + "k_chunks_per_prototype must be a positive int"
    return {"max_character_per_chunk": max_character_per_chunk, "min_character_per_chunk": min_character_per_chunk,
            "skip_split": skip_split, "only_use_metadata": only_use_metadata, "exclude_metadata": exclude_metadata,
            "key_word_document_text": key_word_document_text, "key_word_document_id": key_word_document_id,
            "key_word_document_url": key_word_document_url, "num_questions": num_questions,
            "embedding_function": embedding_function, "num_prototypes": num_prototypes, "random_state": random_state,
            "llm": llm, "temperature": temperature, "openai_api_key": openai_api_key,
            "openai_base_url": openai_base_url, "k_prototypes": k_prototypes,
            "k_chunks_per_prototype": k_chunks_per_prototype}


def split_by_structure(document_list, max_character_per_chunk, min_character_per_chunk, skip_split,
                       only_use_metadata, exclude_metadata, key_word_document_text, key_word_document_id,
                       key_word_document_url):
    """
    Splits a list of documents based on their structure, predefined rules, or metadata conditions.
    The splitting can be controlled with multiple parameters and allows fine-tuned customization
    based on metadata inclusion or exclusion, chunk size, and more.

    :param document_list: A list of dictionaries where each dictionary represents a document.
    :param max_character_per_chunk: An integer representing the maximum allowed characters per chunk.
    :param min_character_per_chunk: An integer specifying the minimum allowed characters for chunks that remain post-splitting.
    :param skip_split: A boolean. If True, document splitting will be bypassed, and the entire content will be treated as a single chunk.
    :param only_use_metadata: A dictionary defining metadata key-value pairs that documents must match to be included.
    :param exclude_metadata: A dictionary specifying metadata key-value pairs that documents must not match to be excluded.
    :param key_word_document_text: A string indicating the key in the document dictionary that holds the document's text content.
    :param key_word_document_id: A string specifying the key in the metadata that holds the document's unique identifier.
    :param key_word_document_url: A string defining the key in the metadata that stores the document's URL.
    :return: A list of dictionaries, where each dictionary contains `text`, `id`, and `metadata` keys,
             representing the split chunks and their corresponding metadata.
    """
    splitter = MarkdownHeaderTextSplitter(
        [("#", "Title"), ("##", "Heading-1"), ("###", "Heading-2"), ("####", "Heading-3"), ("#####", "Heading-4"),
         ("######", "Heading-5")], return_each_line=False)
    documents_list = []

    for doc in document_list:
        skip_doc = False
        if exclude_metadata:
            for key, value in exclude_metadata.items():
                if doc['metadata'].get(key) == value:
                    skip_doc = True
                    break
        if only_use_metadata:
            for key, value in only_use_metadata.items():
                if doc['metadata'].get(key) != value:
                    skip_doc = True
                    break
        if skip_doc:
            continue

        if skip_split:
            chunks = doc[key_word_document_text]
            if isinstance(chunks, str):
                chunks = [chunks, ]
        else:
            chunks = splitter.split_text(doc[key_word_document_text])
        chunk_counter = 0
        for chunk in chunks:
            chunk_counter += 1
            # create structure
            structure = chunk.metadata
            # if isinstance(chunk, Document):
            #    for k, v in chunk.metadata.items():
            #        if structure:
            #            structure += "\n"
            #        structure += k + ": " + v
            chunk = chunk.page_content
            # if no content --> skip
            if len(chunk) < 30:
                continue
            # check if chunk is too long
            if 0 < max_character_per_chunk < len(chunk):
                pattern = r"\.\s*(?:  \n|\n\n)(?!-|-->)"  # split on new lines
                while len(chunk) > 0:  # split as long as necessary
                    if len(chunk) > max_character_per_chunk:
                        if len(chunk[max_character_per_chunk:]) < min_character_per_chunk:
                            curr_chunk = chunk[:len(chunk) - min_character_per_chunk]
                        else:
                            curr_chunk = chunk[:max_character_per_chunk]
                        matches = [m.start() for m in re.finditer(pattern, curr_chunk)]
                        if matches:
                            closest_index = max(matches)
                            if closest_index < min_character_per_chunk:
                                closest_index = len(curr_chunk)
                        else:
                            closest_index = len(curr_chunk)
                        new_chunk = curr_chunk[:closest_index]
                        left_chunk = chunk[closest_index:]
                    else:
                        new_chunk = chunk
                        left_chunk = ""
                    document_dict = {
                        'text': new_chunk,
                        'id': doc['metadata'][key_word_document_id] + f'.{chunk_counter}',
                        'metadata': {
                            'url': doc['metadata'][key_word_document_url],
                            'structure': structure,
                        }
                    }
                    documents_list.append(document_dict)
                    chunk_counter += 1
                    chunk = left_chunk
            else:
                document_dict = {
                    'text': chunk,
                    'id': doc['metadata'][key_word_document_id] + f'.{chunk_counter}',
                    'metadata': {
                        'url': doc['metadata'][key_word_document_url],
                        'structure': structure,
                    }
                }
                documents_list.append(document_dict)
    return documents_list


def __get_document_to_question_chain(num_questions, llm, temperature, openai_api_key, openai_base_url):
    def extract_questions(output):
        llm_answer_text = output.content if hasattr(output, "content") else output
        llm_answer_text = re.sub(r'<think>.*?</think>', '', llm_answer_text, flags=re.DOTALL).strip()
        start_end_text_for_error = "\nBEGINN DER ANTWORT:\n" + llm_answer_text[:150] \
                                   + "\nENDE DER ANTWORT:\n" + llm_answer_text[150:]
        if "<think>" in llm_answer_text:
            return "Gedanken des LLM (think-Tags) konnten nicht entfernt werden." + start_end_text_for_error
        questions = [line.strip("-•'*\" ").strip() for line in llm_answer_text.split("\n") if line.strip()]
        questions = [
            re.sub(r'^\d+[\.\):]\s*', '', line.strip())
            for line in questions
            if line.strip()
        ]
        questions = [line.strip("-•'*\" ").strip() for line in questions if line.strip()]
        filtered_questions = [q for q in questions if q.endswith("?")]
        if len(filtered_questions) == 0:
            return "Keine Fragen in LLM-Antwort gefunden." + start_end_text_for_error
        elif len(filtered_questions) > num_questions * 2:
            return "Viel zu viele Fragen generiert." + start_end_text_for_error
        else:
            return filtered_questions

    input_docs = RunnableMap({
        "num_questions": lambda x: num_questions,
        "heading_info": itemgetter("heading_info"),
        "chunk_text": itemgetter("chunk_text"),
    })
    prompt = ChatPromptTemplate([
        SystemMessagePromptTemplate.from_template(
            read_text_from_ressource(TemplateFiles.QUIM_SYSTEM_PROMPT_TEMPLATE)),  # num_questions
        HumanMessagePromptTemplate.from_template(read_text_from_ressource(TemplateFiles.QUIM_USER_PROMPT_TEMPLATE)),
        # heading_info, chunk_text
    ])
    if not isinstance(llm, ChatOpenAI):
        llm = ChatOpenAI(
            streaming=True,
            temperature=temperature,
            api_key=openai_api_key,
            base_url=openai_base_url,
            model=llm)
    #llm = RunnableLambda(lambda _: "Dies ist eine Testfrage?\nDies ist die zweite Testfrage?\nIst das noch eine Testfrage?")   #TODO: CHANGE BACK

    post_processing = RunnableLambda(extract_questions)
    return input_docs | prompt | llm | post_processing


def docs_to_proptypes(document_list, num_prototypes, embedding_function: Embeddings, num_questions: int,
                      llm: str | ChatOpenAI, temperature: float, openai_api_key: str | SecretStr, openai_base_url: str,
                      random_state, max_retries_per_question):
    """
    Converts a list of documents into a set of representative prototypes using clustering over
    question embeddings generated from document content. This function extracts structural metadata
    and text from each document, generates a number of questions for each document using a chain
    process, and clusters the questions into prototypes for downstream tasks.

    :param document_list: List of input documents to process. Each document must be a dictionary
        with keys such as 'metadata' and 'text'.
    :type document_list: list[dict]
    :param num_prototypes: Number of prototypes to generate through clustering.
    :type num_prototypes: int
    :param embedding_function: Name of the embedding function model to be used for textual data.
    :type embedding_function: str
    :param num_questions: Number of questions to generate per document.
    :type num_questions: int
    :param llm: Large language model object or class to generate questions. This can be a class
        such as ChatOpenAI or similar interfaces.
    :type llm: str | ChatOpenAI
    :param temperature: Temperature parameter to control randomness in the language model's output.
    :type temperature: float
    :param openai_api_key: API key for OpenAI integration, used for question generation.
    :type openai_api_key: str | SecretStr
    :param openai_base_url: URL of the OpenAI API endpoint.
    :type openai_base_url: str
    :param random_state: Random seed for reproducibility of clustering results.
    :type random_state: int
    :param max_retries_per_question: Maximum number of retries for generating questions if failures occur.
    :type max_retries_per_question: int
    :return: list of prototypes as Dictionaries. Keys:
                   prototype_id
                   embedding
                   questions (list of dicts):
                       text
                       question_id
                       chunk_id of document-chunk
                       embedding
    :rtype: list[dict]
    """

    questions_chain = __get_document_to_question_chain(num_questions, llm, temperature, openai_api_key, openai_base_url)

    question_dicts_list = []
    total_num_fails = 0
    last_update = -1
    for idx_doc, doc in enumerate(document_list):
        headings = [f"{key}: {value}" for key, value in doc['metadata']['structure'].items()]
        heading_info = " --> ".join(headings)
        chunk_text = doc['text']
        questions = []
        last_exception = None
        for i in range(max_retries_per_question):
            try:
                questions = questions_chain.invoke({'heading_info': heading_info, 'chunk_text': chunk_text})
                if isinstance(questions, list):
                    break
                else:
                    pass
                    # logger.warning(f"Failed {i}. time to generate questions for {doc['id']}. LLM Answer: {questions}")
            except Exception as e:
                last_exception = e
                logger.warning(f"Failed {i}. time to generate questions for {doc['id']}. Exception: {last_exception}")
                last_update = idx_doc
        if not isinstance(questions, list):
            logger.error(
                f"Totally failed to generate questions for {doc['id']}. {f'Last Exception: {last_exception}' if last_exception else f'Last llm answer: {questions}'}")
            total_num_fails += 1
            last_update = idx_doc
        else:
            for idx_q, q in enumerate(questions):
                question_dicts_list.append({
                    'text': q,
                    'question_id': doc['id'] + '.q' + str(idx_q + 1),
                    'chunk_id': doc['id'],
                    'embedding': embedding_function.embed_query(q)
                })
        if last_update < idx_doc - 99:
            last_update = idx_doc
            logger.info(
                f"Processed {idx_doc + 1}/{len(document_list)} documents, {len(question_dicts_list)} questions generated so far.")
    if total_num_fails:
        logger.error(f"TOTALLY FAILED TO GENERATE QUESTIONS FOR IN TOTAL {total_num_fails} CHUNKS")
    kmeans = KMeans(n_clusters=num_prototypes, random_state=random_state)
    prototype_labels = kmeans.fit_predict([q['embedding'] for q in question_dicts_list])
    prototypes = [{
        'prototype_id': 'P' + str(i),
        'embedding': None,
        'questions': [],
    } for i in range(num_prototypes)]

    for i, proto_id in enumerate(prototype_labels):
        prototypes[proto_id]['questions'].append(question_dicts_list[i])

    for prototype in prototypes:
        questions_dicts_list = prototype['questions']
        all_embeddings = np.array([q["embedding"] for q in questions_dicts_list])
        mean_embedding = np.mean(all_embeddings, axis=0)
        prototype['embedding'] = mean_embedding

    return prototypes


def prepare_for_chroma(connector: DatabaseConnector, prototypes, document_list):
    """
    Prepares and formats the input document data and prototype objects for further processing. This function ensures
    the data, including metadata and embeddings, is properly structured, stored in the database, and returned in
    a format suitable for downstream operations.

    :param connector: A database connector instance used for inserting data into the database.
    :param prototypes: A list of prototype objects, where each prototype contains questions, embeddings, and an
        associated prototype ID.
    :param document_list: A list of document dictionaries, where each dictionary includes text, metadata, and IDs.
    :return: A dictionary containing processed document texts, metadata, IDs, and embeddings.
    :rtype: dict
    """
    _prepare_database(connector)
    for document_dict in document_list:
        kwargs = {
            'ID': document_dict['id'],
            'markdown': document_dict['text'],
            'url': document_dict['metadata']['url'],
            'structure': document_dict['metadata']['structure'],
        }

        insert_into_database(connector, kwargs, 'chunk')

    document_texts = []
    document_metadata = None
    document_ids = []
    document_embeddings = []
    for prototype in prototypes:
        kwargs = {
            'P_ID': prototype['prototype_id'],
        }
        document_ids.append(prototype['prototype_id'])
        document_embeddings.append(prototype['embedding'])
        document_texts.append(json.dumps([q['question_id'] for q in prototype['questions']]))
        # document_metadata.append({})
        for question in prototype['questions']:
            kwargs['question'] = question['text']
            kwargs['ID'] = question['question_id']
            kwargs['C_ID'] = question['chunk_id']
            kwargs['embedding'] = question['embedding']
            insert_into_database(connector, kwargs)

    return {'document_texts': document_texts, 'document_metadata': document_metadata, 'document_ids': document_ids,
            'document_embeddings': document_embeddings}


def _prepare_database(connector: DatabaseConnector):
    if not connector.using_existing:
        with connector.get_connection() as conn:
            cursor = conn.cursor()
            # Fremdschlüssel-Unterstützung aktivieren (nur nötig bei SQLite)
            cursor.execute("PRAGMA foreign_keys = ON")

            # Tabelle: Chunk
            # @formatter:off
            cursor.execute("""CREATE TABLE IF NOT EXISTS chunk (
                                  ID TEXT PRIMARY KEY,
                                  markdown TEXT,
                                  url TEXT,
                                  structure TEXT)""")

            # Tabelle: Question
            cursor.execute("""CREATE TABLE IF NOT EXISTS question (
                                    ID TEXT PRIMARY KEY,
                                    C_ID TEXT,
                                    question TEXT,
                                    embedding TEXT,
                                    P_ID TEXT,
                                    FOREIGN KEY (C_ID) REFERENCES chunk (ID) ON DELETE CASCADE)""")
            # @formatter:on
            conn.commit()


def insert_into_database(connector: DatabaseConnector, name_value: dict, table_name: str = 'question'):
    columns = ', '.join(name_value.keys())
    placeholders = ', '.join(['?' for _ in name_value])
    values = tuple(
        json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict, set)) else v for v in name_value.values())

    query = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
    try:
        with connector.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, values)
    except sqlite3.Error as e:
        print(f"An error occurred: {e}")
        raise
