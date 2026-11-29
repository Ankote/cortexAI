from django.conf import settings
from functools import lru_cache
from sentence_transformers import SentenceTransformer


@lru_cache(maxsize=1) # We cache the model to avoid loading it multiple times, which can be slow.
def get_model():
    """
    Returns the model to use for embeddings.
    """
    

    return SentenceTransformer(settings.EMBEDDING_MODEL)

def embed_documents(texts):
    # 1. get the model
    model = get_model()
    # 2. encode the whole list in one call
    #    (batch_size=32, normalize_embeddings=True)
    text_embedding = model.encode(texts, batch_size=32, normalize_embeddings=True)
    # 3. return a list of lists (hint: .tolist())
    return text_embedding.tolist()


QUERY_PREFIX = "Represent this sentence for searching relevant passages: "
def embed_query(query):
    # same, but add QUERY_PREFIX before the text,
    # and return ONE vector (a list of numbers), not a list of vectors
    model = get_model()
    query_embedding = model.encode(QUERY_PREFIX + query, normalize_embeddings=True)
    return query_embedding.tolist()