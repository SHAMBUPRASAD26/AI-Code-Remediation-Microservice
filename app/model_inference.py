import time
from typing import Tuple

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

# Lightweight model for low-spec systems
MODEL_NAME = "Salesforce/codegen-350M-multi"


class LocalCodeFixModel:
    def __init__(self, model_name: str = MODEL_NAME, device: str | None = None):
        self.model_name = model_name
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")

        self.tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
        self.model = AutoModelForCausalLM.from_pretrained(
            model_name,
            torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
            device_map="auto" if self.device == "cuda" else None,
            trust_remote_code=True,
        )

        if self.device == "cpu":
            self.model = self.model.to("cpu")

    def build_prompt(self, language: str, cwe: str, code: str) -> str:
        """
        Strict prompt to force properly formatted FIXED_CODE and EXPLANATION sections.
        """
        prompt = f"""
You are a senior secure code remediation assistant.

Fix the vulnerability in the following {language} code based on CWE ID {cwe}.

You MUST reply in the EXACT FORMAT below — no markdown, no extra text, no comments:

FIXED_CODE:
<corrected {language} code only — fully rewritten, not partial>

EXPLANATION:
<3–6 sentences explaining the vulnerability and how the fix removes the risk>

Do NOT return the original code.
Do NOT return the VULNERABLE_CODE section.
Do NOT include any other headings.

Vulnerable code:
{code}
"""
        return prompt.strip()

    @torch.no_grad()
    def generate_fix(
        self,
        language: str,
        cwe: str,
        code: str,
        max_new_tokens: int = 512,
        temperature: float = 0.2,
    ) -> Tuple[str, str, int, int, int]:

        prompt = self.build_prompt(language, cwe, code)

        inputs = self.tokenizer(prompt, return_tensors="pt")
        input_ids = inputs["input_ids"].to(self.device)
        input_tokens = input_ids.shape[-1]

        start = time.time()
        outputs = self.model.generate(
            input_ids=input_ids,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            temperature=temperature,
            pad_token_id=self.tokenizer.eos_token_id,
        )
        latency_ms = int((time.time() - start) * 1000)

        generated_ids = outputs[0]
        output_ids = generated_ids[input_tokens:]
        output_tokens = len(output_ids)

        full_text = self.tokenizer.decode(output_ids, skip_special_tokens=True)
        fixed_code, explanation = self._parse_output(full_text)

        return fixed_code, explanation, input_tokens, output_tokens, latency_ms

    def _parse_output(self, text: str) -> Tuple[str, str]:
        """
        Extract FIXED_CODE and EXPLANATION fields from model output.
        """
        fixed_marker = "FIXED_CODE:"
        explanation_marker = "EXPLANATION:"

        fixed_code = ""
        explanation = text.strip()

        if fixed_marker in text and explanation_marker in text:
            try:
                after_fixed = text.split(fixed_marker, 1)[1]
                fixed_part, explanation_part = after_fixed.split(explanation_marker, 1)
                fixed_code = fixed_part.strip()
                explanation = explanation_part.strip()
            except Exception:
                fixed_code = ""
                explanation = text.strip()

        return fixed_code, explanation
