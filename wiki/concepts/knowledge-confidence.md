---
type: concept
title: 知识置信度
date: 2026-06-14
updated: 2026-06-14
tags: ["knowledge-management", "methodology"]
source_count: 1
confidence: low
domain_volatility: low
last_reviewed: 2026-06-14
aliases: ["知识置信度", "Knowledge Confidence", "Confidence Level", "置信度分级"]
---

## Definition

知识置信度（Knowledge Confidence）是 LLM Wiki 方法中对知识节点确定性程度的量化分级系统。置信度分为三档——low（1 个来源）、medium（3+ 个来源）、high（5+ 个来源且无重大矛盾，需用户明确确认）。该机制防止单一来源导致过度自信，同时避免用户的个人写作影响客观统计。

## Key Points

- **low**：1 个来源，自动设置
- **medium**：3+ 个来源，自动设置
- **high**：5+ 个来源且无重大矛盾 → 候选 high（向用户展示等待确认）
- 个人写作（`raw/personal/`）不参与 source_count 计数
- 来源矛盾时必须显式记录，不得静默覆盖
- confidence 晋升 high 必须用户明确回复「确认」或「ok」

## My Position

*暂无个人认知*

## Contradictions

无。

## Sources

- [[llm-wiki-tutorial]]

## Evolution Log

- 2026-06-14（1 sources）：初始定义，来自 LLM Wiki 搭建教程