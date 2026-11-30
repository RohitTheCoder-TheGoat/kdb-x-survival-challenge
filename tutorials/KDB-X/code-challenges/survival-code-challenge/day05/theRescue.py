import pykx as kx
import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer

# pip install sentence-transformers

# =========================================================
# STEP 1: Load logfile.csv
# =========================================================
path = "/home/ubuntu/KX-Automated/kdb_course/tutorials/KDB-X/code-challenges/survival-code-challenge/day05/logfile.csv"
df = pd.read_csv(path)

print("=== LOADED LOGFILE ===")
print(df.head())
print("Columns:", list(df.columns))

# Push into q (keep for reference)
kx.q['logs'] = kx.toq(df)

# =========================================================
# STEP 2: Create embeddings for each text row
# =========================================================
print("\nLoading Sentence Transformer model (paraphrase-MiniLM-L3-v2)...")
model = SentenceTransformer('paraphrase-MiniLM-L3-v2')

texts = df['text'].astype(str).tolist()
embeddings = model.encode(texts, convert_to_numpy=True)   # shape: (n_rows, dim)
print("Embeddings shape:", embeddings.shape)

# =========================================================
# STEP 3: Embed the query + flat L2 nearest-neighbor search
# =========================================================
query = "rescue search mission"
query_vec = model.encode([query], convert_to_numpy=True)[0]   # shape: (dim,)

# L2 (Euclidean) distance from query to every row embedding
# dist = sqrt(sum((a-b)^2))
dists = np.linalg.norm(embeddings - query_vec, axis=1)

# Get indices of the 5 smallest distances (nearest neighbors)
k = 5
nearest_idx = np.argsort(dists)[:k]

print("\n================ DAY 5 RESULTS ================\n")
print(f'5 Nearest Neighbors to: "{query}"\n')

results = df.iloc[nearest_idx].copy()
results['distance'] = dists[nearest_idx]
print(results[['signal', 'text', 'distance']].to_string(index=False))

# =========================================================
# QUIZ ANSWER
# =========================================================
nearest = df.iloc[nearest_idx[0]]
print("\n================ DAY 5 QUIZ ANSWER ================\n")
print(f'Nearest neighbor text : "{nearest["text"]}"')
print(f'Signal number (ANSWER): {nearest["signal"]}')


# ======== Quiz Result =============
'''
Quiz answers
What number is found in the signal column for the nearest neighbor to the phrase “rescue search mission”? 

Acceptable answers:

603
977 
231 
52 
117 
'''