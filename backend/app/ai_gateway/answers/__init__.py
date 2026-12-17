"""NOVA AI answers written without a language model.

- evidence_answer.py: local answers built from the price evidence (Japanese, Chinese, English);
- fallback.py: the reply used when no model is configured or the model fails;
- prompts.py: the system prompt and answer rules given to the model.

The model calls themselves live in the deployment's AI core, which imports these modules.
"""
