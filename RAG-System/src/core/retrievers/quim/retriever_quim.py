import json
import logging

import numpy as np

logger = logging.getLogger(__name__)

from typing import List
from langchain_chroma import Chroma
from langchain_core.retrievers import BaseRetriever
from langchain_core.callbacks import CallbackManagerForRetrieverRun
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.embeddings import Embeddings
from .helper import check_params, split_by_structure, docs_to_proptypes, prepare_for_chroma
from ...ressource_loader import DatabaseConnector


def prepare(document_list, connector, use_existing_databases, llm, max_character_per_chunk=1675, min_character_per_chunk=450, skip_split=False,
            only_use_metadata=None, exclude_metadata=None, key_word_document_text="prepared_markdown",
            key_word_document_id="document_id", key_word_document_url="sourceURL", num_questions=3,
            max_retries_per_question=3, embedding_function='mixedbread-ai/deepset-mxbai-embed-de-large-v1',
            num_prototypes=0, random_state=42, temperature=1, openai_api_key="EMPTY",
            openai_base_url='http://a100.rc.th-b.com:11434/v1', k_prototypes=1, k_chunks_per_prototype=2):
    if num_prototypes == 0:
        num_prototypes = len(document_list)

    check_params(connector, max_character_per_chunk, min_character_per_chunk, skip_split, only_use_metadata,
                 exclude_metadata, key_word_document_text, key_word_document_id, key_word_document_url, num_questions,
                 max_retries_per_question, embedding_function, num_prototypes, random_state, llm, temperature,
                 openai_api_key, openai_base_url, k_prototypes, k_chunks_per_prototype)
    if isinstance(embedding_function, str):
        embedding_function = HuggingFaceEmbeddings(model_name=embedding_function)
    if not use_existing_databases:
        split_doc_list = split_by_structure(document_list, max_character_per_chunk, min_character_per_chunk, skip_split,
                                            only_use_metadata, exclude_metadata, key_word_document_text,
                                            key_word_document_id, key_word_document_url)
        prototypes_list = docs_to_proptypes(split_doc_list, num_prototypes, embedding_function, num_questions, llm,
                                            temperature, openai_api_key, openai_base_url, random_state,
                                            max_retries_per_question)
        chroma_dict = prepare_for_chroma(connector, prototypes_list, split_doc_list)
    else:
        chroma_dict = dict()
    kwargs_retriever = {"k_prototypes": k_prototypes, "k_chunks_per_prototype": k_chunks_per_prototype,
                        "sql_db_connector": connector, "embedding_function": embedding_function}
    return chroma_dict, kwargs_retriever


class RetrieverQUIM(BaseRetriever):
    """
    This class implements a retriever using quim. See this paper https://ieeexplore.ieee.org/document/10781379
    """
    k_prototypes: int
    k_chunks_per_prototype: int
    vectordb: Chroma
    embedding_function: Embeddings
    sql_db_connector: DatabaseConnector

    def _get_relevant_documents(self, query: str, *, run_manager: CallbackManagerForRetrieverRun) -> List[Document]:
        relevant_prototypes = self.vectordb.similarity_search(query=query, k=self.k_prototypes)
        relevant_documents = self.get_chunks_from_prototypes(relevant_prototypes, query)
        return relevant_documents

    def get_chunks_from_prototypes(self, relevant_prototypes, query, verbose=False) -> list[Document]:
        def cosine_distance(vec1, vec2):
            """Compute cosine distance (1 - cosine similarity) between two vectors, as used in Chroma."""
            dot_product = np.dot(vec1, vec2)
            norm1 = np.linalg.norm(vec1)
            norm2 = np.linalg.norm(vec2)
            if norm1 == 0 or norm2 == 0:
                return 1.0  # maximaler Abstand bei Nullvektor
            cosine_sim = dot_product / (norm1 * norm2)
            return 1.0 - cosine_sim

        all_documents = []
        document_id_set = set()

        query_embed = self.embedding_function.embed_query(query)
        for prototype in reversed(relevant_prototypes):
            question_ids = json.loads(prototype.page_content)

            # Step 1: Get relevant question entries
            placeholders = ",".join("?" for _ in question_ids)
            sql = f"""SELECT ID, C_ID, embedding, question FROM question WHERE ID IN ({placeholders})"""
            questions = self._run_sql_SELECT_query(sql, question_ids)

            # Step 2: Calculate similarity scores
            query_vec = np.array(query_embed)
            scored_questions = []

            for q_id, c_id, emb_json, question in questions:
                try:
                    emb_vec = np.array(json.loads(emb_json))
                    score = cosine_distance(query_vec, emb_vec)
                    scored_questions.append((score, c_id, q_id, question))
                except (json.JSONDecodeError, TypeError):
                    logger.error(f"Failed to get score for question {q_id}")

            # Step 3: Sort by similarity and get top-k chunk IDs
            scored_questions.sort()
            # top_c_ids = [c_id for _, c_id in scored_questions]

            added_documents = 0
            if scored_questions:
                # Step 4: Fetch chunks from DB
                placeholders = ",".join("?" for _ in scored_questions)
                sql = f"""SELECT ID, markdown, url, structure FROM chunk WHERE ID IN ({placeholders})"""
                chunks = self._run_sql_SELECT_query(sql, [elem[1] for elem in scored_questions])
                db_chunk_ids = [c[0] for c in chunks]
                for _, chunk_id, question_id, question in scored_questions:
                    if chunk_id in db_chunk_ids and not chunk_id in document_id_set:
                        added_documents += 1
                        db_result_index = db_chunk_ids.index(chunk_id)
                        document_id_set.add(chunks[db_result_index][0])
                        all_documents += [
                            Document(page_content=chunks[db_result_index][1], id=chunks[db_result_index][0],
                                     metadata={'url': chunks[db_result_index][2],
                                               'structure': json.loads(chunks[db_result_index][3]),
                                               'prototype': prototype.id,
                                               'question': question})]
                    if added_documents >= self.k_chunks_per_prototype:
                        break

        for doc in all_documents:
            doc.page_content = (f"Quelle: {doc.metadata['url']}\n"
                                f"Thema/Überschriften: {' --> '.join(doc.metadata['structure'].values())}\n"
                                f"{doc.page_content}")
            if verbose:
                logger.info(doc.page_content)

        return all_documents

    def _run_sql_SELECT_query(self, sql_query, params=None):
        result = []
        with self.sql_db_connector.get_connection() as conn:
            cursor = conn.cursor()
            if params:
                cursor.execute(sql_query, params)
            else:
                cursor.execute(sql_query)
            result = cursor.fetchall()
        return result

    def get_db_paths(self):
        """Returns the database paths used by this retriever."""
        return {"chroma_db": self.vectordb._persist_directory, "sql_db": self.sql_db_connector.database_path}
