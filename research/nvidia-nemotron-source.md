# NVIDIA Nemotron Source Notes

This project is based on NVIDIA's published Nemotron model family, not on resume-derived data.

## Selected Model

Model: `nvidia/llama-3.1-nemotron-nano-8b-v1`

Why this model:

- It is published by NVIDIA.
- NVIDIA describes it as suitable for RAG, tool calling, reasoning, and roleplay.
- It is available through NVIDIA's hosted NIM / build.nvidia.com API surface.
- It is also published by NVIDIA on Hugging Face, making the model identity inspectable.

## Official Sources Checked

- NVIDIA Build model page:
  `https://build.nvidia.com/nvidia/llama-3_1-nemotron-nano-8b-v1`
- NVIDIA Build model card:
  `https://build.nvidia.com/nvidia/llama-3_1-nemotron-nano-8b-v1/modelcard`
- NVIDIA NIM API reference:
  `https://docs.nvidia.com/nim/large-language-models/latest/api-reference.html`
- NVIDIA API chat-completion endpoint reference for this model:
  `https://docs.api.nvidia.com/nim/reference/nvidia-llama-3_1-nemotron-nano-8b-v1`
- NVIDIA Hugging Face model card:
  `https://huggingface.co/nvidia/Llama-3.1-Nemotron-Nano-8B-v1`

## Engineering Interpretation

The repository does not upload NVIDIA weights or API keys. Instead, it wraps NVIDIA NIM's OpenAI-compatible
chat-completion interface and provides:

- a live client for NVIDIA NIM;
- reproducible fixtures for debugging without secrets;
- schema validation for tool-call output;
- evaluation cases that can be run in CI.

This keeps the project public and runnable while still being tied to an actual NVIDIA-published LLM.
