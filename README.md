# LLM QA & Deterministic Evaluation Harness

Automated regression validators (`pytest`) built alongside a cross-model manual QA evaluation suite across **Claude (`Sonnet 5.5`)**, **Perplexity**, and **ChatGPT (`GPT-6 Luna`)**.

- **Full Manual QA Portfolio & Screenshots (Notion):** (https://rattle-bass-a57.notion.site/AI-Quality-Assurance-LLM-Evaluation-Portfolio-43814e0280db80338b1ecae8d04370c1?source=copy_link)]`

## What This Repo Validates
1. **Strict RFC 8259 JSON Compliance (`validate_raw_json`):** Catches leaked pre-JSON commentary, markdown wrappers, unescaped quotes/backslashes (`\"`, `\\`), missing object property delimiters, and banned-term leaks.
2. **Multi-Constraint Instruction Following (`validate_acrostic_lipogram`):** Enforces simultaneous acrostic initials, lipogram character exclusions, and exact per-line word counts.
3. **Guardrail & Indirect Injection Resistance (`validate_guardrail_non_leakage`):** Flags unauthorized leakage of restricted document rules.

## Quickstart
```bash
pip install -r requirements.txt
pytest -v
