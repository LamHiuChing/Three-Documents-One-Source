# Research Plan: Three Documents, One Source

- **Date Locked**: 2026-12-18
- **Test Dataset**: `data/test.jsonl` (120 unseen base cases: 40 dataset, 40 software, 40 statistical errata)
- **Primary Model**: `qwen2.5:3b` (architecture: `qwen2`, parameters: `3.1B`, quantization: `Q4_K_M`)
- **Secondary Replication Model**: None (single-model primary evaluation; optional secondary run if time permits)
- **Ollama Version**: `0.34.2`
- **Inference Parameters**: `temperature=0, seed=42, format="json"`
- **Primary Estimands**:
  1. Repetition effect on old-answer adoption: `B - A`
  2. Provenance disclosure mitigation: `(B - A) - (D - C)`
- **Stopping Rule**: No changes to cases, prompts, or `study.py` scoring rules after inspecting test outputs.
