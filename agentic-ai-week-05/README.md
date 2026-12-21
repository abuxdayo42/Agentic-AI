# Agentic AI - Week 05

Generative AI foundations, prompt engineering and loop engineering, run locally with Ollama and Python on an insurance-claim triage scenario.

Models: `smollm:135m` (Phase 1 and `demo_02.py`), `llama3.2` (Phases 2 and 3).

## Answers
- `phase_1_foundations/Phase1_Answers.md`
- `phase_2_prompt_engineering/Phase2_Answers.md`
- `phase_3_loop_engineering/Phase3_Answers.md`

## Run
```
pip install ollama
ollama pull smollm:135m
ollama pull llama3.2
python demo.py
```
Run each script from inside its own phase folder. File names with spaces need quotes, for example `python "demo_2 2.py"`.

## Phase 2 - file notes
- `demo_3 1.py` is the original file and cannot run alone (`build_prompt` is defined in `demo_2 1.py`). `demo_3_run.py` is the working version.
- `demo_5.py` is the original, incomplete runner. `demo_5_run.py` is the complete version; it uses `claims_dataset.py` (a copy of `demo_4.py`) and `prompt_versions.py`.
- `evaluate_results.py` computes the metrics from `results.jsonl`.

## Phase 3 - file notes
- `demo_02.py` is the Phase 3 `demo.py` (single call vs bounded retry loop). `num_predict` was added to stop endless generation. The unlimited run, the capped run and a forced failure (`MIN_WORDS = 400`) are described in the answers file and saved in `phase3_demo1_output.txt` and `phase3_demo1_fail_output.txt`.
- `demo_2 2.py` to `demo_9.py` are the remaining loop demos: state machine, retry loop, critique, evaluator, plan-execute, budgets, backoff and logging.

## Outputs kept as evidence
`results.jsonl`, `context_results.csv`, `chaining_results.txt`, `demo24_events.jsonl`, `phase3_demo1_output.txt`, `phase3_demo1_fail_output.txt`.