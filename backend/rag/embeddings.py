from sentence_transformers import SentenceTransformer

model = SentenceTransformer("intfloat/e5-base-v2")

def embed(texts):
    return model.encode(texts, normalize_embeddings=True)
