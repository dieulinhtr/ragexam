from sentence_transformers import SentenceTransformer

MODEL_NAME = "keepitreal/vietnamese-sbert"
SAVE_PATH = "./models/vietnamese-sbert"

print(f"Downloading {MODEL_NAME} ...")
model = SentenceTransformer(MODEL_NAME)
model.save(SAVE_PATH)
print(f"Saved model to {SAVE_PATH}")
