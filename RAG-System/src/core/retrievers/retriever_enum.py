import logging

logger = logging.getLogger(__name__)

from enum import Enum


class RetrieverEnum(Enum):
    CONTEXT_WINDOW = "retriever_with_context_window"
    QuIM = "question_to_question_inverted_index_matching"
