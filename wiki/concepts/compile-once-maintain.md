---
type: concept
title: 编译一次、持续维护
date: 2026-06-14
updated: 2026-06-14
tags: ["knowledge-management", "methodology"]
source_count: 1
confidence: low
domain_volatility: low
last_reviewed: 2026-06-14
aliases: ["编译一次持续维护", "Compile Once Maintain", "知识编译模式"]
---

## Definition

编译一次、持续维护（Compile Once, Maintain）是 LLM Wiki 方法论区别于传统 RAG 的核心知识处理模式。它将知识**显式编译**为结构化的 Markdown 页面（Wiki 层），而非隐式存在于向量数据库中每次查询时重新推导。每次摄入新资料时，增量更新已有的概念/实体/来源页面，保持知识图谱的持续一致性。

## Key Points

- 传统 RAG：查询时检索相关片段 → LLM 实时合成 → 结果不持久
- LLM Wiki：摄入时编译为结构化页面 → 查询时直接读取已有知识 → 结果持久化
- 增量维护：新来源追加到已有概念页，而非覆盖
- 所有推理结果回写知识库，不消失于对话历史

## My Position

*暂无个人认知*

## Contradictions

无。

## Sources

- [[llm-wiki-tutorial]]

## Evolution Log

- 2026-06-14（1 sources）：初始定义，来自 LLM Wiki 搭建教程