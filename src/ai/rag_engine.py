from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def get_relevant_context(query, document_chunks, top_n=3):
    """
    Finds and returns the top_n chunks most similar to the user's question.
    """
    if not document_chunks:
        return ""
        
    # Standard vector space modeling to score text relevance
    vectorizer = TfidfVectorizer(stop_words='english')
    
    # Fit data on chunks combined with the active query
    corpus = document_chunks + [query]
    tfidf_matrix = vectorizer.fit_transform(corpus)
    
    # Compare the last element (the query) against all chunks
    similarity_scores = cosine_similarity(tfidf_matrix[-1], tfidf_matrix[:-1])[0]
    
    # Sort and pick the highest scoring chunk indices
    top_indices = similarity_scores.argsort()[-top_n:][::-1]
    
    relevant_chunks = [document_chunks[idx] for idx in top_indices if similarity_scores[idx] > 0.05]
    
    return "\n\n--- Document Context Block ---\n".join(relevant_chunks)
