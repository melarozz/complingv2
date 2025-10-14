import math


def get_chunks(text, max_tokens = 200, overlap = 50, mode = 'words') :
    if not text:
        return []

    if overlap < 0:
        overlap = 0

    if mode == 'chars':
        if max_tokens <= 0:
            return [text]
        size = max_tokens
        step = max(1, size - overlap)
        chunks = []
        for i in range(0, len(text), step):
            chunk = text[i:i + size]
            if not chunk:
                break
            chunks.append(chunk)
            if i + size >= len(text):
                break
        return chunks

    if mode == 'sentences':
        # naive sentence split by punctuation followed by whitespace
        import re
        sentences = re.split(r'(?<=[.!?])\s+', text.strip())
        if max_tokens <= 0:
            return [text]
        chunks = []
        current = []
        current_len = 0
        target = max_tokens  # treat as approximate characters
        for s in sentences:
            s_len = len(s) + 1
            if current and current_len + s_len > target:
                chunks.append(' '.join(current))
                # overlap by last sentence if requested
                if overlap > 0 and current:
                    current = [current[-1]]
                    current_len = len(current[-1])
                else:
                    current = []
                    current_len = 0
            current.append(s)
            current_len += s_len
        if current:
            chunks.append(' '.join(current))
        return chunks

    # default: words
    words = text.split()
    if max_tokens <= 0:
        return [text]
    chunks = []
    step = max(1, max_tokens - overlap)
    for i in range(0, len(words), step):
        chunk_words = words[i:i + max_tokens]
        if not chunk_words:
            break
        chunks.append(" ".join(chunk_words))
        if i + max_tokens >= len(words):
            break
    return chunks


def get_embeddings(texts, model_id = 'sentence-transformers/paraphrase-multilingual-mpnet-base-v2'):
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(model_id)
    return model.encode(texts, show_progress_bar=False).tolist()


def cos_compare(vec_a, vec_b):
    if not vec_a or not vec_b:
        return 0.0
    if len(vec_a) != len(vec_b):
        raise ValueError('Vectors must be the same length')
    dot = sum(a * b for a, b in zip(vec_a, vec_b))
    norm_a = math.sqrt(sum(a * a for a in vec_a))
    norm_b = math.sqrt(sum(b * b for b in vec_b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def get_chunks_tokens(text, tokenizer, max_tokens = 128, overlap = 32):
    if not text:
        return []
    if max_tokens <= 0:
        return [text]
    if overlap < 0:
        overlap = 0
    enc = tokenizer(text, add_special_tokens=False, return_attention_mask=False, return_offsets_mapping=False)
    input_ids = enc["input_ids"]
    chunks = []
    step = max(1, max_tokens - overlap)
    for i in range(0, len(input_ids), step):
        span_ids = input_ids[i:i + max_tokens]
        if not span_ids:
            break
        chunk = tokenizer.decode(span_ids, skip_special_tokens=True)
        chunks.append(chunk)
        if i + max_tokens >= len(input_ids):
            break
    return chunks


