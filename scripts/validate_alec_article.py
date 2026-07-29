#!/usr/bin/env python3
"""Validate an Alec code-problem lesson without third-party dependencies."""

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path
from typing import Any


SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
BLOCK_TYPES = {
    "heading",
    "paragraph",
    "table",
    "code",
    "callout",
    "runner",
    "retrieval",
}


def require(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def nonempty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate_python(source: str, label: str, errors: list[str]) -> None:
    try:
        ast.parse(source)
    except SyntaxError as exc:
        errors.append(f"{label} is not valid Python: {exc.msg} at line {exc.lineno}")


def all_strings(value: Any, minimum: int = 0) -> bool:
    return (
        isinstance(value, list)
        and len(value) >= minimum
        and all(nonempty_string(item) for item in value)
    )


def validate(path: Path) -> list[str]:
    errors: list[str] = []
    try:
        article = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"Cannot read valid JSON: {exc}"]

    require(isinstance(article, dict), "Root must be an object", errors)
    if not isinstance(article, dict):
        return errors

    required = {
        "schemaVersion",
        "kind",
        "slug",
        "metadata",
        "sourceProblem",
        "learningObjective",
        "blocks",
        "finalSolution",
        "transfer",
    }
    require(required <= article.keys(), f"Missing root fields: {sorted(required - article.keys())}", errors)
    require(article.get("schemaVersion") == 1, "schemaVersion must be 1", errors)
    require(article.get("kind") == "alec.code-problem-lesson", "kind is invalid", errors)

    slug = article.get("slug")
    require(isinstance(slug, str) and bool(SLUG.fullmatch(slug)), "slug must be lowercase kebab-case", errors)
    metadata = article.get("metadata")
    require(isinstance(metadata, dict), "metadata must be an object", errors)
    if isinstance(metadata, dict):
        require(nonempty_string(metadata.get("name")), "metadata.name must be non-empty", errors)
        require(
            nonempty_string(metadata.get("description")),
            "metadata.description must be non-empty",
            errors,
        )
        require(
            len(metadata.get("name", "")) <= 120,
            "metadata.name must be at most 120 characters",
            errors,
        )
        require(
            len(metadata.get("description", "")) <= 500,
            "metadata.description must be at most 500 characters",
            errors,
        )

    source = article.get("sourceProblem")
    require(isinstance(source, dict), "sourceProblem must be an object", errors)
    if isinstance(source, dict):
        for key in ("statement", "output", "successCriterion"):
            require(nonempty_string(source.get(key)), f"sourceProblem.{key} must be non-empty", errors)
        require(all_strings(source.get("inputs"), 1), "sourceProblem.inputs must contain strings", errors)

    objective = article.get("learningObjective")
    require(isinstance(objective, dict), "learningObjective must be an object", errors)
    if isinstance(objective, dict):
        for key in ("conceptualBottleneck", "transferablePrinciple", "bridge"):
            require(nonempty_string(objective.get(key)), f"learningObjective.{key} must be non-empty", errors)
        require(all_strings(objective.get("knownConcepts")), "knownConcepts must be a string array", errors)
        require(all_strings(objective.get("newConcepts"), 1), "newConcepts must contain strings", errors)

    blocks = article.get("blocks")
    require(isinstance(blocks, list) and len(blocks) >= 5, "blocks must contain at least five items", errors)
    ids: set[str] = set()
    runner_count = 0
    retrieval_count = 0
    if isinstance(blocks, list):
        for index, block in enumerate(blocks):
            label = f"blocks[{index}]"
            require(isinstance(block, dict), f"{label} must be an object", errors)
            if not isinstance(block, dict):
                continue
            block_id = block.get("id")
            require(isinstance(block_id, str) and bool(SLUG.fullmatch(block_id)), f"{label}.id must be kebab-case", errors)
            if isinstance(block_id, str):
                require(block_id not in ids, f"Duplicate block id: {block_id}", errors)
                ids.add(block_id)
            block_type = block.get("type")
            require(block_type in BLOCK_TYPES, f"{label}.type is invalid", errors)

            if block_type == "heading":
                require(block.get("level") in (2, 3), f"{label}.level must be 2 or 3", errors)
                require(nonempty_string(block.get("text")), f"{label}.text must be non-empty", errors)
            elif block_type == "paragraph":
                require(nonempty_string(block.get("markdown")), f"{label}.markdown must be non-empty", errors)
            elif block_type == "table":
                columns = block.get("columns")
                rows = block.get("rows")
                require(all_strings(columns, 1), f"{label}.columns must contain strings", errors)
                require(isinstance(rows, list) and len(rows) > 0, f"{label}.rows must not be empty", errors)
                if isinstance(columns, list) and isinstance(rows, list):
                    for row_index, row in enumerate(rows):
                        require(
                            isinstance(row, list) and len(row) == len(columns),
                            f"{label}.rows[{row_index}] must match the column count",
                            errors,
                        )
            elif block_type == "code":
                require(nonempty_string(block.get("language")), f"{label}.language must be non-empty", errors)
                require(nonempty_string(block.get("code")), f"{label}.code must be non-empty", errors)
                if block.get("language") == "python" and isinstance(block.get("code"), str):
                    validate_python(block["code"], f"{label}.code", errors)
            elif block_type == "callout":
                require(block.get("tone") in {"concept", "warning", "integrity", "output"}, f"{label}.tone is invalid", errors)
                require(nonempty_string(block.get("title")), f"{label}.title must be non-empty", errors)
                require(nonempty_string(block.get("markdown")), f"{label}.markdown must be non-empty", errors)
            elif block_type == "runner":
                runner_count += 1
                require(isinstance(slug, str) and isinstance(block_id, str) and block_id.startswith(f"{slug}-"), f"{label}.id must start with the lesson slug", errors)
                for key in ("prompt", "concept", "starterCode", "solutionCode"):
                    require(nonempty_string(block.get(key)), f"{label}.{key} must be non-empty", errors)
                require(isinstance(block.get("expectedOutput"), str), f"{label}.expectedOutput must be a string", errors)
                require(all_strings(block.get("hints"), 1), f"{label}.hints must contain strings", errors)
                if isinstance(block.get("starterCode"), str):
                    validate_python(block["starterCode"], f"{label}.starterCode", errors)
                if isinstance(block.get("solutionCode"), str):
                    validate_python(block["solutionCode"], f"{label}.solutionCode", errors)
            elif block_type == "retrieval":
                retrieval_count += 1
                for key in ("prompt", "answer", "explanation"):
                    require(nonempty_string(block.get(key)), f"{label}.{key} must be non-empty", errors)

    require(2 <= runner_count <= 4, "Include between two and four runner blocks", errors)
    require(retrieval_count >= 1, "Include at least one retrieval block", errors)

    final = article.get("finalSolution")
    require(isinstance(final, dict), "finalSolution must be an object", errors)
    if isinstance(final, dict):
        for key in ("language", "code", "outputContract", "verification"):
            require(nonempty_string(final.get(key)), f"finalSolution.{key} must be non-empty", errors)
        require(all_strings(final.get("steps"), 1), "finalSolution.steps must contain strings", errors)
        if final.get("language") == "python" and isinstance(final.get("code"), str):
            validate_python(final["code"], "finalSolution.code", errors)

    transfer = article.get("transfer")
    require(isinstance(transfer, dict), "transfer must be an object", errors)
    if isinstance(transfer, dict):
        for key in ("patternName", "principle", "pitfall"):
            require(nonempty_string(transfer.get(key)), f"transfer.{key} must be non-empty", errors)
        require(all_strings(transfer.get("checklist"), 3), "transfer.checklist needs at least three strings", errors)
        examples = transfer.get("examples")
        require(isinstance(examples, list) and len(examples) >= 2, "transfer.examples needs at least two examples", errors)

    serialized = json.dumps(article, ensure_ascii=False)
    require("—" not in serialized, "Functional Alec prose must not contain em dashes", errors)

    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("article", type=Path)
    args = parser.parse_args()
    errors = validate(args.article)
    if errors:
        print(f"INVALID: {args.article}")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"VALID: {args.article}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
