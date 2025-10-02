import tiktoken

from langchain_text_splitters import TokenTextSplitter


def check_params(chunk_size, minimum_chunk_size, chunk_overlap, skip_split, only_use_metadata, exclude_metadata,
                 key_word_document_text, key_word_document_id, key_word_document_url, encoding_name,
                 context_window_size, k):
    pre_err_txt = "Found parameter error in retriever args during preparing creation of Context-Window-Retriever: "
    assert isinstance(chunk_size, int) and chunk_size > 0, pre_err_txt + "chunk_size must be a positive int"
    assert isinstance(chunk_overlap, int) and chunk_overlap >= 0, pre_err_txt + "chunk_overlap must be a int >= 0"
    assert isinstance(minimum_chunk_size,
                      int) and 0 <= minimum_chunk_size <= chunk_size, pre_err_txt + "minimum_chunk_size must be a int >= 0 and <= chunk_size"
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
    assert isinstance(encoding_name, str), pre_err_txt + "encoding_name must be a str"
    assert isinstance(context_window_size,
                      int) and context_window_size >= 0, pre_err_txt + "context_window_size must be a int >= 0"
    assert isinstance(k, int) and k >= 1, pre_err_txt + "k must be a positive int"
    return {"chunk_size": chunk_size, "minimum_chunk_size": minimum_chunk_size, "chunk_overlap": chunk_overlap,
            "skip_split": skip_split, "only_use_metadata": only_use_metadata, "exclude_metadata": exclude_metadata,
            "key_word_document_text": key_word_document_text, "key_word_document_id": key_word_document_id,
            "key_word_document_url": key_word_document_url, "encoding_name": encoding_name,
            "context_window_size": context_window_size, "k": k}


def split_by_tokens_and_prepare_for_chroma(document_list, chunk_size, minimum_chunk_size, chunk_overlap, skip_split,
                                           only_use_metadata, exclude_metadata, key_word_document_text,
                                           key_word_document_id, key_word_document_url, encoding_name):
    """Splits documents into smaller chunks based on a specified token size and overlap.
    :param document_list: List of documents to be split in form of List[Dicts]
    :param chunk_size: Size of each chunk in tokens (only used if skip_split is False)
    :param minimum_chunk_size: Minimum size of each chunk in tokens (only used if skip_split is False)
    :param chunk_overlap: Number of overlapping tokens between chunks (only used if skip_split is False)
    :param skip_split: Weather to skip the splitting of documents (if True: value of key_word_document_text should be a list of text_chunks)
    :param only_use_metadata: Dictionary to filter documents based on metadata [key of metadata: value so chunk is used]
    :param exclude_metadata: Dictionary to filter documents based on metadata [key of metadata: value so chunk is not used]
    :param key_word_document_text: Key word to access the text in the document
    :param key_word_document_url: Key word to access the URL in the document
    :param key_word_document_id: Key word to access the ID in the document in the metadata
    :param encoding_name: Encoding name for the text splitter
    :return: List of dictionaries containing the split documents with metadata [keys: text, id, url, previous_id, next_id]
    """

    text_splitter = TokenTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap, encoding_name=encoding_name)
    tokenizer = tiktoken.get_encoding(encoding_name)
    document_texts = []
    document_metadata = []
    document_ids = []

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
            chunks = text_splitter.split_text(doc[key_word_document_text])
        for idx, chunk in enumerate(chunks):
            if len(tokenizer.encode(chunk)) < minimum_chunk_size and idx > 0 and idx == len(chunks) - 1:
                document_texts[-1] += chunk
                document_metadata[-1]['next_id'] = ''
                continue
            document_texts.append(chunk)
            document_metadata.append({
                'url': doc['metadata'][key_word_document_url],
                'previous_id': doc['metadata'][key_word_document_id] + f'.{idx - 1}' if idx > 0 else '',
                'next_id': doc['metadata'][key_word_document_id] + f'.{idx + 1}' if idx < len(chunks) - 1 else '',
            })
            document_ids.append(doc['metadata'][key_word_document_id] + f'.{idx}')

    return {'document_texts': document_texts, 'document_metadata': document_metadata, 'document_ids': document_ids}
