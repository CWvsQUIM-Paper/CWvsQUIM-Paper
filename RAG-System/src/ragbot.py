import logging

logger = logging.getLogger(__name__)

from typing import Iterator

from langchain_core.messages import BaseMessage
from langchain_openai import ChatOpenAI
from langchain_core.runnables.utils import Output
from pydantic import SecretStr

from core import RetrieverEnum, RetrieverFactory, build_chain


class RAGBot:
    """
    RAGBot is a class that implements a Retrieval-Augmented Generation (RAG) system. You can choose from different retrievers
    """
    stream_config = {"configurable": {"session_id": "any"}}

    def __init__(self,
                 # Basic RAG settings
                 llm: str | ChatOpenAI,
                 retriever_strategy: RetrieverEnum,
                 document_list: list,

                 # LLM settings
                 temperature: float = 0.1,
                 openai_api_key: str | SecretStr = "EMPTY",
                 openai_base_url: str = "http://a100.rc.th-b.com:11434/v1",
                 use_user_group: bool = True,

                 # Retriever args
                 retriever_args: dict = None,
                 vectordb_args: dict = None,
                 ):
        """
        Initializes the RAGBot with the given parameters.
        :param llm: String of model name or instance of ChatOpenAI
        :param retriever_strategy: Strategy for the retriever
        :param document_list: List of dicts with keys: text, url, id, other keys can be necessary depending on the retriever strategy
        :param temperature: temperature for the LLM
        :param openai_api_key: openai api key
        :param openai_base_url: base url for the openai api or local llm
        :param use_user_group: if True, the user group is used in the prompt
        :param retriever_args: retriever args, depending on the retriever strategy
        :param vectordb_args: vector db args
        """
        # internal variables --> init before use in setter
        self._retriever = None
        self._chain = None
        if retriever_args is None:
            retriever_args = dict()
        if vectordb_args is None:
            vectordb_args = dict()
        self._retriever_args = retriever_args
        self._vectordb_args = vectordb_args
        self._document_list = None
        self._retriever_strategy = None

        self.temperature = temperature
        self.openai_api_key = openai_api_key if isinstance(openai_api_key, SecretStr) else SecretStr(openai_api_key)
        self.openai_base_url = openai_base_url
        self.use_user_group = use_user_group

        self.llm = llm
        self.document_list = document_list
        self.retriever_args = retriever_args
        self.vectordb_args = vectordb_args
        self.retriever_strategy = retriever_strategy
        logger.info("Finished initializing rag-bot")

    def call_chat(self, query: str, user_group: str = None) -> BaseMessage:
        """Calls a chatmessage from LLM"""
        input_message = {"question": query, "user_group": user_group}
        return self._chain.invoke(input_message, RAGBot.stream_config)

    def stream_chat(self, query: str, user_group: str = None) -> Iterator[Output]:
        """Streams a chatmessage from an LLM"""
        input_message = {"question": query, "user_group": user_group}
        return self._chain.stream(input_message, RAGBot.stream_config)

    def get_relevant_documents(self, query: str) -> list[dict]:
        result = []
        relevant_docs = self.retriever._get_relevant_documents(query=query, run_manager=None)
        for doc in relevant_docs:
            result.append({'id': doc.id, 'text': doc.page_content, 'metadata': doc.metadata})
        return result

    def get_db_paths(self):
        return self.retriever.get_db_paths()

    # getter and setter for llm
    @property
    def llm(self):
        return self._llm

    @llm.setter
    def llm(self, value):
        #print("Setting llm...")
        if not isinstance(value, str) and not isinstance(value, ChatOpenAI):
            raise ValueError("llm must be a string or an instance of ChatOpenAI")
        if isinstance(value, ChatOpenAI):
            self._llm = value
            self.temperature = value.temperature
        elif isinstance(value, str):
            self._llm = ChatOpenAI(
                streaming=True,
                temperature=self.temperature,
                api_key=self.openai_api_key,
                base_url=self.openai_base_url,
                model=value)
        if self._check_if_chain_can_be_updated():
            self._update_chain()

    # Getter und Setter for 'document_list'
    @property
    def document_list(self):
        return self._document_list

    @document_list.setter
    def document_list(self, value):
        #print("Setting document_list...")
        if not isinstance(value, list):
            raise ValueError("document_list has to be a list.")
        for item in value:
            if not isinstance(item, dict):
                raise ValueError("document_list must be a list of dicts.")
        renew_retriever = False
        if self._document_list is list:
            for old, new in zip(self._document_list, value):
                if old['id'] != new['id']:
                    renew_retriever = True
                    break
            else:
                if len(self._document_list) != len(value):
                    renew_retriever = True
        self._document_list = value
        if renew_retriever and self._check_if_retriever_can_be_updated():
            self._update_retriever()

    # Getter und Setter for 'retriever_args'
    @property
    def retriever_args(self):
        return self._retriever_args

    @retriever_args.setter
    def retriever_args(self, value):
        #print("Setting retriever args...")
        if not isinstance(value, dict):
            raise ValueError("retriever_args must be a dictionary.")
        if self._retriever_args != value:
            self._retriever_args = value
            if self._check_if_retriever_can_be_updated():
                self._update_retriever()

    # Getter und Setter for 'vectordb_args'
    @property
    def vectordb_args(self):
        return self._vectordb_args

    @vectordb_args.setter
    def vectordb_args(self, value):
        #print("Setting vectordb args...")
        if not isinstance(value, dict):
            raise ValueError("vectordb_args must be a dictionary.")
        if self._vectordb_args != value:
            self._vectordb_args = value
            if self._check_if_retriever_can_be_updated():
                self._update_retriever()

    # Getter und Setter for 'retriever_strategy'
    @property
    def retriever_strategy(self):
        return self._retriever_strategy

    @retriever_strategy.setter
    def retriever_strategy(self, value):
        #print("Setting retriever strategy...")
        if not isinstance(value, RetrieverEnum):
            raise ValueError("retriever_strategy must be an instance of RetrieverEnum.")
        if self._retriever_strategy == value:
            return  # no change
        self._retriever_strategy = value

        if self._check_if_retriever_can_be_updated():
            self._update_retriever()  # Automatically update retriever

    # Getter und Setter for 'retriever'
    @property
    def retriever(self):
        """Retriever is automatically updated and cannot be set manually."""
        return self._retriever

    def _check_if_retriever_can_be_updated(self):
        return (self._retriever_strategy is not None
                and self._document_list is not None
                and self._retriever_args is not None)

    def _check_if_chain_can_be_updated(self):
        return (self._llm is not None
                and self._retriever is not None)

    def _update_retriever(self):
        """Internal method to update retriever based on the strategy."""
        #print("Updating retriever...")
        self._retriever = RetrieverFactory.create_retriever(self.retriever_strategy, document_list=self.document_list,
                                                            retriever_args=self.retriever_args,
                                                            vectordb_args=self._vectordb_args)
        if self._check_if_chain_can_be_updated():
            self._update_chain()

    def _update_chain(self):
        """Internal method to update chain based on the LLM and retriever."""
        #print("Updating chain...")
        self._chain = build_chain(self.llm, self.retriever, self.use_user_group)
