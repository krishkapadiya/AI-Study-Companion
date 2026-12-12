def split_text_into_chunks(text, chunk_size=1000, chunk_overlap=200):
    """
    Splits a large string of text into smaller overlapping chunks 
    so the AI doesn't lose context between paragraphs.
    """
    words = text.split()
    chunks = []
    
    # Simple word-count based chunking
    step = chunk_size - chunk_overlap
    for i in range(0, len(words), step):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)
        if i + chunk_size >= len(words):
            break
            
    return chunks
