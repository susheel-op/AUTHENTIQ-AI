import traceback
from typing import Dict, Any, Optional
import torch
from app.core.logging import logger

MODEL_NAME = "BananaMind/BananaMind-2-AI-Detect"
MAX_CHARS = 6000

class BananaMindTextModelService:
    """
    Service wrapper for BananaMind-2-AI-Detect causal language model
    evaluating AI-generated versus human-written text probability.
    """

    def __init__(self, model_id: str = MODEL_NAME, device: str = "cpu"):
        self.model_id = model_id
        self.device = torch.device(device)
        self.tokenizer = None
        self.model = None
        self._is_loaded = False
        self.human_token_id: Optional[int] = None
        self.ai_token_id: Optional[int] = None
        
        self._load_model()

    @property
    def is_loaded(self) -> bool:
        return self._is_loaded and self.model is not None and self.tokenizer is not None

    def _load_model(self):
        try:
            from transformers import AutoTokenizer, AutoModelForCausalLM

            logger.info(f"Loading BananaMind tokenizer from {self.model_id}...")
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_id)

            logger.info(f"Loading BananaMind model from {self.model_id} onto {self.device}...")
            try:
                self.model = AutoModelForCausalLM.from_pretrained(
                    self.model_id,
                    dtype="auto"
                )
            except (TypeError, ValueError):
                # Fallback for transformers versions requiring torch_dtype
                self.model = AutoModelForCausalLM.from_pretrained(
                    self.model_id,
                    torch_dtype="auto"
                )

            self.model.to(self.device)
            self.model.eval()

            # Detect token IDs for " human" and " ai"
            human_encoded = self.tokenizer.encode(" human", add_special_tokens=False)
            ai_encoded = self.tokenizer.encode(" ai", add_special_tokens=False)

            self.human_token_id = human_encoded[-1] if human_encoded else self.tokenizer.encode("human", add_special_tokens=False)[-1]
            self.ai_token_id = ai_encoded[-1] if ai_encoded else self.tokenizer.encode("ai", add_special_tokens=False)[-1]

            logger.info(
                f"BananaMind-2-AI-Detect loaded successfully. "
                f"Token IDs -> human: {self.human_token_id}, ai: {self.ai_token_id}"
            )
            self._is_loaded = True

        except Exception as e:
            logger.error(f"Failed to load BananaMind text model: {e}\n{traceback.format_exc()}")
            self._is_loaded = False
            self.model = None
            self.tokenizer = None

    @torch.no_grad()
    def predict(self, text: str) -> Dict[str, Any]:
        """
        Evaluates AI vs Human generation probability for input text.
        Limits input text to 6000 characters and applies prompt template:
            Text: <text>
            Label:
        Returns dictionary with prediction, human_probability, and ai_probability.
        """
        if not self.is_loaded or self.model is None or self.tokenizer is None:
            raise RuntimeError("BananaMind text model is not loaded.")

        if self.human_token_id is None or self.ai_token_id is None:
            raise RuntimeError("BananaMind target token IDs are not initialized.")

        # Limit input text to 6000 characters
        trimmed_text = text[:MAX_CHARS] if text else ""
        prompt = f"Text: {trimmed_text}\nLabel:"

        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)
        outputs = self.model(**inputs)

        # Obtain logits of final token position
        final_logits = outputs.logits[0, -1, :]

        # Extract logits for ' human' and ' ai' tokens
        human_logit = final_logits[self.human_token_id]
        ai_logit = final_logits[self.ai_token_id]

        target_logits = torch.stack([human_logit, ai_logit])
        probs = torch.softmax(target_logits, dim=0)

        human_prob = float(probs[0].item())
        ai_prob = float(probs[1].item())

        prediction = "ai" if ai_prob >= human_prob else "human"

        return {
            "prediction": prediction,
            "human_probability": human_prob,
            "ai_probability": ai_prob
        }
