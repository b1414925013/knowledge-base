---
type: concept
title: LLM Wiki 方法论
date: 2026-06-14
updated: 2026-06-14
tags: ["knowledge-management", "methodology", "llm"]
source_count: 1
confidence: low
domain_volatility: low
last_reviewed: 2026-06-14
aliases: ["LLM Wiki 方法论", "LLM Wiki Methodology", "Karpathy LLM Wiki", "llm-wiki"]
---

## Definition

LLM Wiki 方法论（LLM Wiki Methodology）是由 Andrej Karpathy 提出的一种个人知识库构建模式。核心理念是「你只负责剪藏，LLM 负责理解和沉淀」——人类负责收集和保存原始资料，LLM 负责将资料编译为结构化的知识图谱（Wiki 层），实现「编译一次、持续维护」而非传统 RAG 的「每次查询重新推导」。

## Key Points

- 知识被**显式编译**为概念/实体/来源/合成页面，而非隐式存在于向量数据库中
- 每次摄入（INGEST）更新多个关联页面，保证知识图谱的连贯性
- 所有操作记入日志，所有来源通过 SHA-256 哈希校验完整性
- 矛盾来源显式记录，不得静默覆盖
- confidence 分级管理，避免单一来源过度自信

## My Position

*暂无个人认知*

## Contradictions

无。

## Sources

- [[llm-wiki-tutorial]]

## Evolution Log

- 2026-06-14（1 sources）：初始定义，来自 LLM Wiki 搭建教程