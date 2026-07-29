# Alec code-problem teaching contract

## Purpose

Turn an answer into a transferable mental model. The learner should be able to identify the same problem shape in a different setting.

## Article sequence

1. **Orientation**: State what the problem is really asking beneath its story.
2. **Bottleneck**: Name the missing conceptual move in plain language.
3. **Concrete example**: Use the smallest example that preserves the mechanism.
4. **Representation change**: Show the before and after shape or state.
5. **Familiar bridge**: Translate unfamiliar syntax into a tool the learner knows.
6. **Mechanism**: Trace input, operation, and output.
7. **Staged construction**: Add one justified piece of the solution at a time.
8. **Ideal solution**: Present complete runnable code.
9. **Integrity check**: Address leakage, edge cases, complexity, and output format.
10. **Transfer**: Name the general pattern and apply it to other domains.
11. **Retrieval**: Ask the learner to reconstruct the key decision.

## Explanation units

For every important line or operation, answer:

- What type and shape enters?
- What does each row, element, or state represent?
- What changes?
- What type and shape leaves?
- Why does the next step need that output?

Do not narrate punctuation or restate code in English.

## Familiar-tool bridges

Use a bridge when a library operation hides a mechanism the learner understands elsewhere.

Examples:

| Unfamiliar operation | Familiar bridge                                           |
| -------------------- | --------------------------------------------------------- |
| `groupby().mean()`   | loop over unique keys, mask matching rows, take each mean |
| `Series.map(lookup)` | list comprehension or dictionary lookup                   |
| SQL `JOIN`           | align records by a shared key                             |
| memoization          | dictionary storing answers already computed               |
| recursion            | stack of unfinished function calls                        |
| vectorization        | apply one operation to an entire array                    |

Show the bridge once. Return to the idiomatic tool after the mechanism is clear.

## Runner progression

Each runner should test one learning step:

1. reproduce a demonstrated transformation;
2. predict or inspect its intermediate output;
3. adapt it to the original problem;
4. apply the pattern to a new setting.

Exact-output grading should tolerate no hidden randomness. Set random seeds where needed.

## Transfer checklist

The final checklist should consist of questions the learner can ask on a new problem. Avoid instructions tied to names from the source problem.

For repeated-entity data, for example:

1. What does one row represent?
2. Which values are measurements and which are identifiers?
3. What history belongs to each entity?
4. Which summary of that history predicts the target?
5. How should two entities' summaries be combined?
6. Was the summary calculated using training or past data only?

## Claims

Label uncertain performance claims. If a solution has not been run against the hidden grader, say it is designed to meet the target, not that it will meet it.

Treat validation as part of the concept:

- split before learning aggregates, encoders, or scalers;
- calculate historical features from training data only;
- preserve order for temporal problems;
- keep related groups together when group leakage is possible.
