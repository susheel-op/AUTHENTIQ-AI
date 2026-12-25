from transformers import AutoTokenizer, AutoModelForCausalLM

MODEL_ID = "BananaMind/BananaMind-2-AI-Detect"

print("Downloading tokenizer...")
tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)

print("Downloading BananaMind model...")
model = AutoModelForCausalLM.from_pretrained(
    MODEL_ID,
    dtype="auto"
)

print("BananaMind model downloaded successfully!")