import logging

logger = logging.getLogger(__name__)

from langchain_core.retrievers import BaseRetriever
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.embeddings import Embeddings

from .retriever_enum import RetrieverEnum
from .context_window.retriever_context_window import prepare as cw_prepare
from .quim.retriever_quim import prepare as quim_prepare, RetrieverQUIM
from .context_window.retriever_context_window import RetrieverWithContextWindow
from .. import ressource_loader


class RetrieverFactory:
    @staticmethod
    def create_retriever(strategy: RetrieverEnum, document_list, vectordb_args, retriever_args) -> BaseRetriever:
        database_name = vectordb_args.get("database_name", strategy.value)
        collection_name = vectordb_args.get('collection_name', 'rag')
        embedding_function = vectordb_args.get('embedding_function', 'mixedbread-ai/deepset-mxbai-embed-de-large-v1')
        if isinstance(embedding_function, str):
            embedding_function = HuggingFaceEmbeddings(model_name=embedding_function)
        use_existing_databases = vectordb_args.get("use_existing_databases", False)

        general_checks(document_list, database_name, collection_name, embedding_function, use_existing_databases)

        pre_err_txt = f"Parameter-Error in retriever_args during creating the retriever with strategy {strategy.name}: "
        # STRATEGY: CONTEXT_WINDOW
        if strategy == RetrieverEnum.CONTEXT_WINDOW:
            logger.info("Creating retriever with strategy CONTEXT_WINDOW")

            chroma_dict, kwargs_retriever = cw_prepare(document_list, use_existing_databases=use_existing_databases, **retriever_args)

            vector_db = ressource_loader.initialize_chroma_with_check(texts=chroma_dict.get('document_texts'),
                                                                      text_ids=chroma_dict.get('document_ids'),
                                                                      text_metadata=chroma_dict.get('document_metadata'),
                                                                      database_name=database_name,
                                                                      collection_name=collection_name,
                                                                      embedding_function=embedding_function,
                                                                      use_existing=use_existing_databases)

            return RetrieverWithContextWindow(vectordb=vector_db, **kwargs_retriever)
        # STRATEGY: QuIM
        elif strategy == RetrieverEnum.QuIM:
            logger.info("Creating retriever with strategy QuIM")
            if not retriever_args.get('embedding_function', False):
                retriever_args['embedding_function'] = embedding_function

            db_connector = ressource_loader.DatabaseConnector(database_name + ".sqlite3", use_existing_databases)

            chroma_dict, kwargs_retriever = quim_prepare(document_list, db_connector, use_existing_databases=use_existing_databases, **retriever_args)
            vector_db = ressource_loader.initialize_chroma_with_check(texts=chroma_dict.get('document_texts'),
                                                                      text_ids=chroma_dict.get('document_ids'),
                                                                      text_metadata=chroma_dict.get('document_metadata'),
                                                                      embeddings=chroma_dict.get('document_embeddings'),
                                                                      database_name=database_name,
                                                                      collection_name=collection_name,
                                                                      embedding_function=embedding_function,
                                                                      use_existing=use_existing_databases)
            return RetrieverQUIM(vectordb=vector_db, **kwargs_retriever)
        else:
            raise ValueError(f"Unbekannte Retriever-Strategie: {strategy}")


def general_checks(document_list, database_name, collection_name, embedding_function, use_existing_databases):
    pre_err_txt = f"Parameter-Error during creating the retriever: "

    # Checks if the document_list is valid
    assert isinstance(document_list, list) and \
           all(isinstance(item, dict) for item in document_list), \
        pre_err_txt + "document_list must be a list of dicts"

    pre_err_txt = f"Parameter-Error in vectordb_args during creating the retriever: "
    # Checks if the vectordb_args for vector_db are valid
    assert isinstance(database_name, str), pre_err_txt + "database_name must be a str"
    assert isinstance(collection_name, str), pre_err_txt + "collection_name must be a str"
    assert isinstance(embedding_function, Embeddings), \
        pre_err_txt + "embedding_function must be a str or Embedding"
    assert isinstance(use_existing_databases, bool), pre_err_txt + "use_existing_databases must be a bool"
