import numpy as np

def search(query_embedding, index, chunks, k=5):
    D, I = index.search(np.array([query_embedding]), k)
    return [chunks[i] for i in I[0]]
