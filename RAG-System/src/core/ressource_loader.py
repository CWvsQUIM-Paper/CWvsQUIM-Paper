import os
import shutil
from enum import Enum
import logging
import chromadb
import sqlite3

logger = logging.getLogger(__name__)

from pathlib import Path
from langchain_chroma import Chroma
from langchain_core.embeddings import Embeddings

TEMPLATE_DIR = "./../data/prompts/"
DATABASE_DIR = "./../data_local/databases/"
MODEL_DIR = "./../data_local/models/"

system_prompt_template_only_answer_wo_default_answer_filename = 'system_prompt_only_answer_wo_default_answer.txt'
system_prompt_template_only_answer_default_answer_filename = 'system_prompt_only_answer_default_answer.txt'
instruction_prompt_template_filename = 'instruction_prompt_template.txt'
instruction_with_user_group_template_filename = 'instruction_with_user_group_prompt_template.txt'
context_template_filename = 'context_prompt_template.txt'

quim_system_prompt_template_filename = 'quim_system_prompt.txt'
quim_user_prompt_template_filename = 'quim_user_prompt_template.txt'

os.environ['HF_HOME'] = os.path.abspath(MODEL_DIR)


class TemplateFiles(Enum):
    # System Prompts
    SYSTEM_PROMPT_TEMPLATE = os.path.join(TEMPLATE_DIR, system_prompt_template_only_answer_default_answer_filename)

    # Instruction Prompts
    INSTRUCTION_PROMPT_TEMPLATE = os.path.join(TEMPLATE_DIR, instruction_prompt_template_filename)
    INSTRUCTION_WITH_USER_GROUP_PROMPT_TEMPLATE = os.path.join(TEMPLATE_DIR, instruction_with_user_group_template_filename)

    # Helping Prompts
    CONTEXT_TEMPLATE = os.path.join(TEMPLATE_DIR, context_template_filename)

    # other prompts
    QUIM_SYSTEM_PROMPT_TEMPLATE = os.path.join(TEMPLATE_DIR, quim_system_prompt_template_filename)
    QUIM_USER_PROMPT_TEMPLATE = os.path.join( TEMPLATE_DIR, quim_user_prompt_template_filename)


def initialize_chroma_with_check(embedding_function: Embeddings, texts: list, text_ids: list,
                                 text_metadata: list, database_name: str, collection_name: str, use_existing: bool,
                                 embeddings: list[list] = None):
    database_path = os.path.join(DATABASE_DIR, database_name)

    if not use_existing:
        if os.path.exists(database_path):
            logger.info(f"Existing database found {database_path}, deleting")
            shutil.rmtree(database_path)
        logger.info("Creating new database...")
        if not embeddings:
            vectorstore = Chroma.from_texts(persist_directory=database_path, collection_name=collection_name,
                                            embedding=embedding_function,
                                            collection_metadata={"hnsw:space": "cosine"},
                                            texts=texts, metadatas=text_metadata, ids=text_ids)
        else:
            client = chromadb.PersistentClient(path=database_path)
            collection = client.get_or_create_collection(name=collection_name, metadata={"hnsw:space": "cosine"})

            collection.add(
                documents=texts,
                embeddings=embeddings,  # eigene Embeddings
                metadatas=text_metadata,
                ids=text_ids
            )

            vectorstore = Chroma(
                collection_name=collection_name,
                persist_directory=database_path,
                embedding_function=embedding_function,
                collection_metadata={"hnsw:space": "cosine"},
            )

    else:
        if os.path.exists(database_path):
            logger.info(f"Loading existing database {database_path} without adding new documents!")
            vectorstore = Chroma(persist_directory=database_path, collection_name=collection_name,
                                 embedding_function=embedding_function, collection_metadata={"hnsw:space": "cosine"})
            """existing_ids = set(vectorstore._collection.get()['ids'])
            missing_ids = set(text_ids) - existing_ids
            if missing_ids:
                logger.info(f"The following ids are missing: {missing_ids}. Adding new documents...")
    
                new_texts = [text for text, text_id in zip(texts, text_ids) if text_id in missing_ids]
                new_ids = [txt_id for txt_id in text_ids if txt_id in missing_ids]
                new_metadata = [metadata for metadata, text_id in zip(text_metadata, text_ids) if
                                text_id in missing_ids]
    
                vectorstore.add_texts(texts=new_texts, metadatas=new_metadata, ids=new_ids)
            else:
                logger.info("All ids already present. Loaded.")"""
        else:
            logger.error(f"Database {database_path} does not exist, but use_existing is set to True. Cannot proceed.")
            raise FileNotFoundError(f"Database {database_path} does not exist.")

    return vectorstore


class DatabaseConnector:
    def __init__(self, database_name: str, use_existing: bool):
        if use_existing:
            self.using_existing = True
            self.database_path = os.path.join(DATABASE_DIR, database_name)
            if not os.path.exists(self.database_path):
                logger.error(f"SQL-Database {self.database_path} does not exist.")
                raise FileNotFoundError(f"SQL-Database {self.database_path} does not exist.")
            else:
                logger.info(f"Using existing SQL-database {self.database_path}")
        else:
            self.using_existing = False
            os.makedirs(DATABASE_DIR, exist_ok=True)
            if database_name.endswith(".sqlite3") or database_name.endswith(".sqlite"):
                self.database_path = os.path.join(DATABASE_DIR, database_name)
            else:
                self.database_path = os.path.join(DATABASE_DIR, database_name + ".sqlite3")
            database_path_object = Path(self.database_path)
            if database_path_object.exists():
                logger.info(f"Existing SQL-database found {self.database_path}, removing and using new database")
                database_path_object.unlink()
            else:
                logger.info(f"Creating new SQL-database {self.database_path}")

    def get_connection(self):
        return sqlite3.connect(self.database_path)


def read_text_from_ressource(template_type: TemplateFiles):
    filename = str(template_type.value)
    with open(filename, "r", encoding="utf-8") as file:
        return file.read()
