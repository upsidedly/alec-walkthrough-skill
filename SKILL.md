---
name: teach-code-problems-for-alec
description: Turn a coding, data science, or algorithm problem and an optional learner attempt into a conceptual, transferable teaching article packaged as a validated .alec.json file. Use when a learner needs to understand why an ideal solution works, connect unfamiliar syntax to concepts they already know, practise the reasoning in runnable exercises, and import the result into Alec's article-style lesson viewer.
---

# Teach Code Problems for Alec

Produce a lesson that teaches the reasoning behind an ideal solution. Do not produce a dressed-up answer key.

## Required resources

Read:

- `references/teaching-contract.md` before designing the lesson.
- `references/alec-article-schema.json` before writing the output.

Use:

- `scripts/validate_alec_article.py` to validate the final `.alec.json`.
- `scripts/render_alec_mdx.py` only when an MDX preview or current-codebase handoff is requested.
- `assets/chess-match-example.alec.json` as a structural example, not as reusable prose.

## Workflow

### 1. Establish the learner boundary

Extract from the request:

- the problem statement and output contract;
- the learner's attempted solution;
- concepts and tools the learner already understands;
- the exact point of confusion.

When the learner boundary is not stated, infer conservatively from their attempt. Do not ask for a full learner profile when the code already provides enough evidence.

### 2. Solve and verify the problem

Find the simplest ideal solution that is likely to meet the stated metric or correctness requirement.

Verify:

- output type and ordering;
- edge cases;
- validation integrity and leakage risks;
- runtime and memory constraints;
- compatibility with allowed libraries.

Do not teach an unverified solution. Distinguish a proven result from a likely competition heuristic.

### 3. Name the conceptual bottleneck

Write one sentence in this form:

> The missing idea is ___, because ___.

Prefer the highest transferable abstraction. Examples:

- reshape event data into entity histories;
- replace identifiers with behavioural measurements;
- store repeated subproblem answers;
- preserve an invariant while transforming state;
- choose a representation that exposes the pattern.

### 4. Build the explanation from concrete to abstract

Use this order unless the problem requires a different dependency order:

1. State what one input row or value represents.
2. Show a tiny worked example.
3. Show the required change in data shape or state.
4. Explain each operation as input, transformation, output.
5. Bridge unfamiliar syntax to a familiar equivalent.
6. Introduce the formal name only after the learner sees the mechanism.
7. Build the solution in stages.
8. Present the complete ideal solution.
9. Extract a reusable checklist.
10. Test transfer with a different domain.

For data problems, show shapes and row meanings. For algorithms, show state and invariants. For APIs, show request, transformation, response, and failure paths.

### 5. Design runnable practice

Include two to four `runner` blocks:

- first: isolate the smallest new transformation;
- middle: combine the transformation with the problem's data;
- final: complete or adapt the solution.

Every runner must include:

- a unique ID prefixed by the lesson slug;
- a prompt that tests one stated idea;
- runnable starter code;
- exact expected output;
- a complete solution for grading or hints;
- the concept being tested.

Do not ask the learner to invent an operation that has not been demonstrated.

Include at least one `retrieval` block that asks for reasoning, not syntax.

### 6. Encode the article

Write one UTF-8 JSON file named `<slug>.alec.json`.

Conform exactly to `references/alec-article-schema.json`.

Keep prose functional:

- explain, illustrate, or carry a point in every sentence;
- do not use em dashes;
- use `Exercise:` wording for runner prompts;
- do not describe code as obvious, simple, trivial, or magic;
- separate observed facts, assumptions, and recommendations;
- never infer numeric meaning from an identifier.

### 7. Validate and hand off

Run:

```bash
python3 scripts/validate_alec_article.py path/to/<slug>.alec.json
```

Fix every reported error.

When an MDX preview is requested, run:

```bash
python3 scripts/render_alec_mdx.py \
  path/to/<slug>.alec.json \
  --output-dir path/to/output
```

Return links to:

- the `.alec.json` lesson bundle;
- the `.mdx` preview and exercise companion when generated;
- the skill archive when packaging was requested.

## Quality gate

Reject the draft and revise it if any answer is yes:

- Does the lesson begin with unexplained specialist machinery?
- Does it explain syntax without explaining the representation?
- Does it show the final code before the learner can predict its main transformation?
- Does a runner require an untaught leap?
- Is the reusable principle missing or limited to the original story?
- Could a validation score be inflated by target leakage?
- Does the final code violate the problem's output contract?
