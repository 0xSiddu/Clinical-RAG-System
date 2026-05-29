import tiktoken
import fitz  # PyMuPDF
import io

# 500-token chunks with 50-token overlap
CHUNK_SIZE = 500
OVERLAP = 50

encoding = tiktoken.get_encoding("cl100k_base")

def extract_text_and_chunk(pdf_bytes: bytes):
    """
    Extracts text from a PDF and chunks it into overlapping segments based on tokens.
    Returns a list of dicts:
    [
        {
            "chunk_index": int,
            "page_number": int,
            "text": str,
            "char_start": int,
            "char_end": int
        }, ...
    ]
    """
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    page_count = len(doc)
    chunks = []
    chunk_index = 0

    for page_num in range(page_count):
        page = doc[page_num]
        text = page.get_text()
        
        if not text.strip():
            continue

        tokens = encoding.encode(text)
        
        start_idx = 0
        while start_idx < len(tokens):
            end_idx = min(start_idx + CHUNK_SIZE, len(tokens))
            chunk_tokens = tokens[start_idx:end_idx]
            chunk_text = encoding.decode(chunk_tokens)
            
            # Simple approximation for char start/end based on proportion, 
            # as exact character mapping from tiktoken is complex.
            # In a strict production setting you might map tokens back to string offsets precisely.
            # Here we just store relative approximations or skip exact offsets for simplicity if not strictly needed.
            # We will store length-based offsets for now.
            char_start = 0  # Simplified
            char_end = len(chunk_text) # Simplified
            
            chunks.append({
                "chunk_index": chunk_index,
                "page_number": page_num + 1,  # 1-indexed
                "text": chunk_text,
                "char_start": char_start,
                "char_end": char_end
            })
            chunk_index += 1
            
            if end_idx == len(tokens):
                break
                
            # Move start index forward, considering overlap
            start_idx += (CHUNK_SIZE - OVERLAP)
            
    return chunks, page_count
