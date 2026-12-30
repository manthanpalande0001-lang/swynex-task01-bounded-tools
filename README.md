# Task 01: Define bounded tools

Simulated support triage agent. All data is synthetic.

## Files
- `TOOL_CONTRACT.md`: the deliverable
- `input/`: original files, unchanged
- `src/tools.py`: the two read-only tools
- `src/run_validation.py`: tests
- `output/validation-results.csv`: expected, observed, pass/fail, evidence
- `output/decisions.csv`: decision for each of the 24 records
- `output/test-log.txt`: raw tool responses

## Setup and run
Python 3.8 or later, no extra packages. From this folder:

    python src/run_validation.py

## Workflow (original to output)
1. Reviewed `practice-data.csv` (24 records, 5 fields) and the data dictionary.
2. Recorded the assumptions below.
3. Wrote the contract, then the tools.
4. Ran the tests, which write everything in `output/`. Input files are not edited.

## Assumptions
- The three intent/action pairs in the practice data are the whole policy.
- `role` must be one of the three in the data. It does not change the decision.
- Anything missing or unlisted is denied.

## Limitations
- The policy was derived from the practice data, so 24/24 shows consistency, not accuracy on new cases.
- The data does not say who may approve a plan change; no approval step is built.
- `role` is taken as given. There is no authentication.
- No language model is connected; intent is assumed to be already labelled.
- Read-only access is enforced by which tools are registered, not by an OS sandbox.
