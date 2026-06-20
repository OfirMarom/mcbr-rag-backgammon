# mcbr-rag-backgammon

An implementation of **Multi-Case-Based Reasoning Retrieval-Augmented Generation (MCBR-RAG)** for backgammon position analysis.

The system reads backgammon books (PDF), extracts board diagrams and expert annotations, converts each diagram into a structured game position, learns a latent representation of positions, and uses those latents to retrieve similar expert-analysed cases at query time. Retrieved cases are injected as in-context examples into an LLM prompt to improve the model's analysis of new positions.

## Overview

The project combines three things:

1. **A vision pipeline** that turns scanned book pages into structured backgammon positions (SSD + CNN models built on TensorFlow).
2. **A case-based reasoning store** built from positions and their associated expert analyses (Robertie, Magriel, Trice).
3. **A RAG layer** that retrieves the top-k most similar cases by cosine similarity over learned position latents and feeds them to an LLM (Groq / Together AI) for generation.

The pipeline produces both `rag_off` (zero-shot) and `rag_on` (case-augmented) prompts, supporting head-to-head comparison of generation quality across models.

## Repository layout

```
glb.py                    Global configuration, paths, constants, table-of-contents metadata
run_pipeline.py           Top-level pipeline driver (vision + cases + latents)
llm_api.py                Thin wrapper for Groq and Together AI chat completions

game/                     Backgammon domain model (Position, Player, Roll, Move, Point)
pipeline/                 Vision + latent training stages (_1 … _10)
pipeline_cases/           Case extraction stages from book PDFs (_1 … _6)
processing/               Reusable processing classes used by pipeline stages
processing_cases/         Book-specific case builders (Robertie01, Magriel01, Trice01)
ssd/                      Custom SSD loss, metrics, and model code
custom_tf/                Custom TensorFlow metrics
utils/                    File I/O, board-image-to-object conversion, rollout data
experiments/              Retrieval-quality and generation-quality experiments
results/                  Experiment outputs (per-model JSON results)
assets/                   Reference board images
unit_tests/               Unit tests for the pipeline components
requirements.txt          Python dependencies
```

Several local directories (`gitignore/`, `temp/`) are runtime-only and not tracked.

## The pipeline

`run_pipeline.py` orchestrates two passes:

**Case extraction (`pipeline_cases/`)**
1. `_1_page_boards.py` — locate board diagrams within book pages
2. `_2_create_pages.py` — render page images
3. `_3_ssd.py` — SSD detection of board regions
4. `_4_index_board_images.py` — index detected boards
5. `_5_build_cases.py` — build per-book cases (position, roll, move, expert analysis)
6. `_6_label_cases.py` — assign topic labels from each book's table of contents

**Vision + latents (`pipeline/`)**
1. `_1_images_from_positions.py` — synthesise training images from positions
2. `_2_landmark_images.py` / `_3_landmarks_cnn.py` — landmark detection CNN
3. `_4_parts_from_images.py` / `_5_parts_cnn.py` — point/bar parts CNN
4. `_6_latent_training_data.py` / `_7_latent_nn.py` — train the latent embedding network
5. `_8_cases_board_images_to_text.py` — recover positions from extracted board images
6. `_9_cases_latent.py` — compute latents for every case
7. `_10_set_test_cases.py` — designate a held-out test split (seeded)

A run can be invoked with a fresh model dir or a backed-up one to skip the vision stages and reuse previously trained CNNs.

## RAG at query time

`processing/context_builder.py` loads all non-test cases that have latents, computes cosine similarity of the new case's `before` and `after` latents against every stored case (averaged), and returns the top-k. `processing/prompt_builder.py` then assembles a prompt with the role, the encoded question, and (optionally) the retrieved expert examples wrapped in `START CONTEXT … END CONTEXT`.

Positions are serialised as JSON with point keys `1`–`24` plus `bar`, e.g. `"1": {"X": 2}` or `"bar": {"O": 1, "X": 2}`.

## Experiments

`experiments/run.py` drives multiple independent runs (different `test_case_seeds` from `glb.py`) and, for each run, evaluates a panel of models:

- `meta-llama/Meta-Llama-3.1-405B-Instruct-Turbo`
- `meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo`
- `meta-llama/Meta-Llama-3.1-8B-Instruct-Turbo`
- `meta-llama/Llama-3-70b-chat-hf`
- `Qwen/Qwen2-72B-Instruct`
- `mistralai/Mixtral-8x7B-Instruct-v0.1`

For each test case both a `rag_off` and a `rag_on` prompt are sent; responses are saved to `results/llm-<model>.json`. `experiments/retrieval_quality/` and `experiments/generation_quality/` contain the data-collection (`_1_get_data.py`) and summary (`_2_summary.py`) scripts.

## Setup

This project targets Windows and was developed against the dependency versions pinned in `requirements.txt`.

```bash
pip install -r requirements.txt
pip install torch==1.12.0+cu116 torchvision==0.13.0+cu116 torchaudio==0.12.0+cu116 -f https://download.pytorch.org/whl/torch_stable.html
pip install https://github.com/jllllll/bitsandbytes-windows-webui/releases/download/wheels/bitsandbytes-0.41.1-py3-none-win_amd64.whl
```

Notable pinned versions: `tensorflow==2.10.1`, `torch==1.12.0+cu116`. `transformers`, `datasets`, `accelerate`, `pymupdf`, `pdf2image`, `pillow`, `scikit-learn`, `joblib`, `faker`, `elasticdeform`, and `matplotlib` are also required.

### API keys

`llm_api.py` reads the following environment variables:

- `GROQ_API_KEY` — for Groq-hosted models
- `TOGETHERAI_API_KEY` — for Together AI–hosted models

Provider is selected by `glb.LLMProviders` (`groq` or `together_ai`).

## Running

End-to-end pipeline for a single run:

```python
from run_pipeline import run_pipeline
import glb
run_pipeline(test_case_seed=glb.test_case_seeds[0])
```

Pass `model_dir=<path to a backup>` to skip the vision-training stages and reuse pre-trained CNNs.

Full experiment sweep:

```bash
python experiments/run.py
```

This iterates over the configured run range, executes the pipeline per run, and writes generation results to `results/llm-<model>.json`.

## Data sources

Cases are extracted from three backgammon books, with per-book builders in `processing_cases/`:

- `robertie01.pdf` — *Modern Backgammon* (Robertie)
- `magriel01.pdf` — *Backgammon* (Magriel)
- `trice01.pdf` — *Backgammon Boot Camp* (Trice)

The page-range → topic mappings in `glb.tables_of_contents` are used to label each case with a strategic topic (e.g. *Priming Strategy*, *Blitz Strategy*, *Backgames and Holding Games*).
