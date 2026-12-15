"""Experiment settings

The example itself (its text, PDDL, allowed actions) lives in kitchen.py and kitchen-domain.pddl.
"""

SIZES = (1, 2, 4)  # loaf counts that get a problem file

# Prompt variants: name -> (loaves, tag of the removed sentence or None, nonsense words?)
VARIANTS = {
    "full":    (1, None, False),
    "C":       (1, "C", False),   # control: irrelevant sentence removed
    "P1":      (1, "P1", False),  # pragmatic: oven-door rule removed
    "P2":      (1, "P2", False),  # pragmatic: knife rule removed
    "S1":      (1, "S1", False),  # semantic: knife's location removed
    "S2":      (1, "S2", False),  # semantic: child-lock rule removed
    "full-R":  (1, None, True),
    "P1-R":    (1, "P1", True),
    "P2-R":    (1, "P2", True),
    "full-x2": (2, None, False),
    "full-x4": (4, None, False),
}

RUNS = 5  # answers per model per prompt

# Models: "key" is the variable name in .env; "options" are extra request settings.
GROQ = "https://api.groq.com/openai/v1"
MODELSCOPE = "https://api-inference.modelscope.ai/v1"  # free: about 2,000 calls/day, reportedly 500 per model
NVIDIA = "https://integrate.api.nvidia.com/v1"         # free developer program: about 40 requests/minute
MODELS = {
    "qwen3.8-27b": {"sdk": "openai", "model": "qwen/qwen3.8-27b", "base_url": GROQ, "key": "GROQ_API_KEY",
                    "options": {"max_tokens": 950}},  # Groq free tier allows 1000 output tokens/minute
    "gpt-oss-20b": {"sdk": "openai", "model": "openai/gpt-oss-20b", "base_url": GROQ, "key": "GROQ_API_KEY",
                    "options": {"max_tokens": 8192}},  # Groq's default (2048) cuts its reasoning short
    # Larger open-weight models on free tiers (added after the first run, 2026-12-04)
    "gpt-oss-120b": {"sdk": "openai", "model": "openai/gpt-oss-120b", "base_url": GROQ, "key": "GROQ_API_KEY",
                     "options": {"max_tokens": 8192}},  # big sibling of gpt-oss-20b, same settings
    "qwen3.5-397b": {"sdk": "openai", "model": "Qwen/Qwen3.5-397B-A17B", "base_url": MODELSCOPE,
                     "key": "MODELSCOPE_API_KEY", "options": {"max_tokens": 16000}},  # largest Qwen with a free host
    "deepseek-v4-pro": {"sdk": "openai", "model": "deepseek-ai/DeepSeek-V4-Pro-0813", "base_url": MODELSCOPE,
                        "key": "MODELSCOPE_API_KEY", "options": {"max_tokens": 16000}},
    "nemotron-3-ultra": {"sdk": "openai", "model": "nvidia/nemotron-3-ultra-550b-a55b", "base_url": NVIDIA,
                         "key": "NVIDIA_API_KEY", "options": {"max_tokens": 16000}},
    "gpt-4.1": {"sdk": "openai", "model": "gpt-4.1", "key": "OPENAI_API_KEY"},
    "gpt-5-mini": {"sdk": "openai", "model": "gpt-5-mini", "key": "OPENAI_API_KEY"},
    "claude-opus-5-5": {"sdk": "anthropic", "model": "claude-opus-5-5", "key": "ANTHROPIC_API_KEY"},
}
