---
name: humanize-chinese-tech-writing
description: Polish Chinese technical architecture documents, design notes, PR explanations, performance reports, and presentation drafts so they sound like a senior engineer wrote them rather than AI-generated text. Use when the user asks to remove AI flavor, make a Chinese technical document more natural, make a talk/document read like human writing, reduce template language, improve flow, or adapt engineering content for a meeting or presentation.
---

# Humanize Chinese Technical Writing

Use this skill to revise Chinese technical documents into natural, engineer-written prose while preserving technical accuracy. The goal is not to make the writing casual or vague; it is to make it sound like a real engineer explaining a real system.

## Workflow

1. Read the whole document before editing. Identify the intended audience, the speaking context, and the technical claims that must not change.
2. Preserve facts, boundaries, command names, metrics, file names, APIs, and architecture relationships. Do not invent new implementation details.
3. Rewrite at the paragraph and section level, not sentence-by-sentence mechanically. Improve the order of ideas when needed.
4. Prefer concrete engineering language over generic praise. Explain why a design choice matters in this system.
5. Keep the user's voice: direct, practical, and technically grounded. Avoid over-polished marketing tone.
6. After editing, scan for AI-like patterns and remove them if they do not carry technical meaning.

## What To Remove

- Template transitions such as “首先/其次/最后” when the list does not need them.
- Empty value claims such as “显著提升性能”, “充分发挥优势”, “提供强大能力” unless followed by a concrete mechanism.
- Repeated summaries that restate the same point at the end of every section.
- Over-balanced phrasing where every paragraph has the same rhythm.
- Vague words such as “赋能”, “生态”, “场景化能力”, “极大优化”, “高效可靠” unless they are terms used by the project.
- Excessive bullet lists when the content should be a normal explanation.

## What To Prefer

- Start sections with the real engineering question being answered.
- Use causal phrasing: “因为…所以…”, “这避免了…”, “代价是…”, “边界在…”.
- Use precise contrast when useful: name the operation the code actually performs, instead of borrowing a more familiar but inaccurate term.
- Keep section titles narrow and honest. Name the one subsystem actually discussed, instead of claiming the whole product.
- Keep a few natural spoken connectors for presentation drafts, but avoid filler.
- Use tables only when comparison is clearer than prose.

## Technical Accuracy Rules

- Do not soften correctness boundaries. If a feature is not implemented, say it is not implemented or omit it.
- Do not rename a lower-level operation with a higher-level term it does not implement. If the code looks up a key, checks existence, or enumerates keys, say that.
- Distinguish the hot path from the fallback path. If the normal write is conditional and a read happens only on conflict, say that explicitly.
- Distinguish backend latency from benchmark setup/checksum outside the backend when describing performance.
- Preserve caveats that prevent overclaiming, but make them short.

## Editing Shape

For a talk document:
- Keep a clear opening: one sentence for what the technology is, one sentence for what we built, one sentence for why it matters.
- Put motivation before code structure.
- Put architecture before detailed read/write flows.
- Put performance mechanisms after correctness semantics, so the audience trusts the design before hearing numbers.
- End with one useful conclusion, not a grand summary.

For a PR or design document:
- Use tighter wording and fewer rhetorical phrases.
- Keep implementation boundaries explicit.
- Prefer “current PR does X; it does not do Y” when scope matters.

## Final Pass Checklist

Before returning the edit, check:

- Does each section answer a specific question?
- Are repeated claims merged?
- Are all “advantages” tied to a concrete mechanism?
- Are implementation and non-goals clearly separated?
- Does it still sound like the same engineer could say it in a meeting?
