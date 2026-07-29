#!/usr/bin/env python3
"""Render an .alec.json lesson to MDX and a runner companion JSON file."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def cell(value: Any) -> str:
    return str(value).replace("|", "\\|").replace("\n", "<br />")


def render(article: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    lines = [
        "---",
        f"title: {json.dumps(article['metadata']['name'], ensure_ascii=False)}",
        "---",
        "",
        article["metadata"]["description"],
        "",
    ]
    exercises: dict[str, Any] = {}

    for block in article["blocks"]:
        kind = block["type"]
        if kind == "heading":
            lines.extend([f"{'#' * block['level']} {block['text']}", ""])
        elif kind == "paragraph":
            lines.extend([block["markdown"], ""])
        elif kind == "table":
            if block.get("caption"):
                lines.extend([block["caption"], ""])
            columns = block["columns"]
            lines.append("| " + " | ".join(cell(value) for value in columns) + " |")
            lines.append("| " + " | ".join("---" for _ in columns) + " |")
            for row in block["rows"]:
                lines.append("| " + " | ".join(cell(value) for value in row) + " |")
            lines.append("")
        elif kind == "code":
            if block.get("caption"):
                lines.extend([block["caption"], ""])
            lines.extend([
                f"```{block['language']}",
                block["code"],
                "```",
                "",
            ])
        elif kind == "callout":
            lines.extend([
                f"> **{block['title']}**",
                ">",
                *[f"> {line}" for line in block["markdown"].splitlines()],
                "",
            ])
        elif kind == "runner":
            prompt = block["prompt"]
            if not prompt.startswith("Exercise:"):
                prompt = f"Exercise: {prompt}"
            lines.extend([
                f"**Exercise**: {prompt.removeprefix('Exercise:').strip()}",
                "",
                f'<PythonRunner id="{block["id"]}" />',
                "",
            ])
            exercises[block["id"]] = {
                "defaultCode": block["starterCode"],
                "expectedOutput": block["expectedOutput"],
                "solutionCode": block["solutionCode"],
                "hints": block["hints"],
                "concept": block["concept"],
            }
        elif kind == "retrieval":
            lines.extend([
                f"**Check**: {block['prompt']}",
                "",
                "<details>",
                "<summary>Answer</summary>",
                "",
                block["answer"],
                "",
                block["explanation"],
                "",
                "</details>",
                "",
            ])

    lines.extend([
        "## Complete solution",
        "",
        f"```{article['finalSolution']['language']}",
        article["finalSolution"]["code"],
        "```",
        "",
        "## Reapply the pattern",
        "",
        article["transfer"]["principle"],
        "",
    ])
    for item in article["transfer"]["checklist"]:
        lines.append(f"- {item}")
    lines.append("")

    return "\n".join(lines), exercises


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("article", type=Path)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    article = json.loads(args.article.read_text(encoding="utf-8"))
    mdx, exercises = render(article)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    slug = article["slug"]
    mdx_path = args.output_dir / f"{slug}.mdx"
    exercise_path = args.output_dir / f"{slug}.exercises.json"
    mdx_path.write_text(mdx, encoding="utf-8")
    exercise_path.write_text(
        json.dumps(exercises, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(mdx_path)
    print(exercise_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
