import logging

logger = logging.getLogger(__name__)

from ..ressource_loader import TemplateFiles, read_text_from_ressource
from operator import itemgetter

from langchain_core.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate, \
    PromptTemplate, format_document
from langchain_core.runnables import RunnablePassthrough, RunnableLambda


def combine_documents(docs, document_prompt, document_separator="\n\n"):
    doc_strings = [format_document(doc, document_prompt) for doc in docs]
    return document_separator.join(doc_strings)


def build_chain(llm, retriever, use_user_group=False):
    instr_template = TemplateFiles.INSTRUCTION_WITH_USER_GROUP_PROMPT_TEMPLATE if use_user_group \
        else TemplateFiles.INSTRUCTION_PROMPT_TEMPLATE
    llm_prompt = ChatPromptTemplate([
        SystemMessagePromptTemplate.from_template(
            read_text_from_ressource(TemplateFiles.SYSTEM_PROMPT_TEMPLATE)),
        HumanMessagePromptTemplate.from_template(read_text_from_ressource(instr_template)),
    ])
    document_prompt = PromptTemplate.from_template(read_text_from_ressource(TemplateFiles.CONTEXT_TEMPLATE))
    document_seperator = "\n\n"

    retrieve_documents = {"docs": itemgetter("question") | retriever,
                          "question": itemgetter("question"),
                          "user_group": itemgetter("user_group")} | RunnablePassthrough()

    prepare_context = {
        "context": lambda x: combine_documents(x['docs'], document_prompt, document_seperator),
        "question": itemgetter("question"),
        "user_group": itemgetter("user_group"),
    }

    return retrieve_documents | prepare_context | llm_prompt | llm
