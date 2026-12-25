import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

MODEL_ID = "BananaMind/BananaMind-2-AI-Detect"

print("Loading BananaMind tokenizer...")
tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)

print("Loading BananaMind model...")
model = AutoModelForCausalLM.from_pretrained(
    MODEL_ID,
    dtype="auto"
).eval()

HUMAN_ID = tokenizer.encode(
    " human",
    add_special_tokens=False
)[0]

AI_ID = tokenizer.encode(
    " ai",
    add_special_tokens=False
)[0]


def classify(text):
    prompt = f"Text: {text}\nLabel:"

    inputs = tokenizer(
        prompt,
        return_tensors="pt"
    )

    with torch.no_grad():
        logits = model(**inputs).logits[0, -1]

    probs = torch.softmax(
        logits[[HUMAN_ID, AI_ID]].float(),
        dim=0
    )

    human_probability = probs[0].item()
    ai_probability = probs[1].item()

    if human_probability > ai_probability:
        label = "HUMAN"
    else:
        label = "AI"

    return label, human_probability, ai_probability


# Test text
text = """
Artificial intelligence is changing the way people work and learn.
Students can use AI tools to understand difficult concepts and
explore new ideas, but human judgment is still important.
"""

label, human_prob, ai_prob = classify(text)

print("\n========== RESULT ==========")
print("Prediction:", label)
print(f"Human probability: {human_prob:.4f}")
print(f"AI probability:    {ai_prob:.4f}")
print("============================")