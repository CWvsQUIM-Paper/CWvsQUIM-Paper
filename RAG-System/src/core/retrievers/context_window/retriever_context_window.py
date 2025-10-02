import logging

logger = logging.getLogger(__name__)

from typing import List
from langchain_chroma import Chroma
from langchain_core.retrievers import BaseRetriever
from langchain_core.callbacks import CallbackManagerForRetrieverRun
from langchain_core.documents import Document
from .helper import check_params, split_by_tokens_and_prepare_for_chroma


def prepare(document_list, use_existing_databases, chunk_size=128, minimum_chunk_size=100, chunk_overlap=0, skip_split=False,
            only_use_metadata=None, exclude_metadata=None, key_word_document_text="prepared_markdown",
            key_word_document_id="document_id", key_word_document_url="sourceURL", encoding_name="gpt2",
            context_window_size=2, k=2):

    check_params(chunk_size, minimum_chunk_size, chunk_overlap, skip_split, only_use_metadata, exclude_metadata,
                 key_word_document_text, key_word_document_id, key_word_document_url, encoding_name,
                 context_window_size, k)

    if not use_existing_databases:
        chroma_dict = split_by_tokens_and_prepare_for_chroma(document_list, chunk_size, minimum_chunk_size, chunk_overlap,
                                                         skip_split, only_use_metadata, exclude_metadata,
                                                         key_word_document_text, key_word_document_id,
                                                         key_word_document_url, encoding_name)
    else:
        chroma_dict = dict()
    kwargs_retriever = {"context_window_size": context_window_size, "k": k}
    return chroma_dict, kwargs_retriever


class RetrieverWithContextWindow(BaseRetriever):
    """
    This class implements a retriever that retrieves documents from a vector database and expands the context.
    """
    k: int
    context_window_size: int
    vectordb: Chroma

    def _get_relevant_documents(self, query: str, *, run_manager: CallbackManagerForRetrieverRun) -> List[Document]:

        relevant_documents = self.vectordb.similarity_search(query=query, k=self.k)
        if self.context_window_size > 0:
            self.expand_context_for_docs(relevant_documents)

        return relevant_documents

    def expand_context_for_docs(self, retrieved_documents, verbose=False):
        """
        This function expands the context of the retrieved documents by adding the previous and next documents
        :param verbose: If True, print the context before and after the retrieved document
        :param retrieved_documents: List of retrieved documents
        :return: Nothing
        """
        for document in retrieved_documents:
            # documents before
            before_docs = []
            next_doc_id_to_be_retrieved = document.metadata['previous_id']
            for _ in range(self.context_window_size):
                if next_doc_id_to_be_retrieved:
                    new_doc = self.vectordb.get_by_ids([next_doc_id_to_be_retrieved, ])[0]
                    before_docs.append(new_doc)
                    next_doc_id_to_be_retrieved = new_doc.metadata['previous_id']
                else:
                    break
            before_docs.reverse()

            # documents after
            after_docs = []
            next_doc_id_to_be_retrieved = document.metadata['next_id']
            for _ in range(self.context_window_size):
                if next_doc_id_to_be_retrieved:
                    new_doc = self.vectordb.get_by_ids([next_doc_id_to_be_retrieved, ])[0]
                    after_docs.append(new_doc)
                    next_doc_id_to_be_retrieved = new_doc.metadata['next_id']
                else:
                    break

            document_seperator = ""
            context_before = document_seperator.join([document.page_content for document in before_docs])
            context_after = document_seperator.join([document.page_content for document in after_docs])
            document.page_content = f"Quelle: {document.metadata['url']}:\n" + context_before \
                                    + document.page_content + context_after

            if verbose:
                logger.info(document.page_content)

    def set_context_window_size(self, new_value):
        self.context_window_size = new_value

    def get_context_window_size(self):
        return self.context_window_size

    def get_db_paths(self):
        """Returns the database paths used by this retriever."""
        return {"chroma_db": self.vectordb._persist_directory}
