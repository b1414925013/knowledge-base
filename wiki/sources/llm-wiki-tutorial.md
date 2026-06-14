---
type: source
title: LLM Wiki 搭建教程
date: 2026-06-14
source_url: 
domain: 
author: 
tags: ["llm-wiki", "tutorial", "knowledge-management"]
processed: true
raw_file: raw/articles/LLM Wiki 搭建教程.md
raw_sha256: 7e09b9fd0bcf047a3e763bfc02894339459099817a0084463549f24aad1a01a8
last_verified: 2026-06-14
possibly_outdated: false
language: zh-CN
canonical_source: 
---

> **来源未知**：该文件无标准 frontmatter，标题从第一个 `#` 标题提取。

## Summary

本文是一份完整的 Karpathy LLM Wiki 个人知识库搭建教程。核心哲学是「你只负责剪藏，LLM 负责理解和沉淀」，与传统 RAG 的「每次查询重新推导」模式形成根本区别。文章详细定义了 Raw/Wiki/Outputs 三层架构、目录结构、6 大操作流程（INGEST/QUERY/LINT/REFLECT/MERGE/ADD-QUESTION）、关键规则（SHA-256 哈希、wikilink 格式、confidence 分级、系统文件隔离），以及从零搭建到首次标定的完整步骤。

## Key Points

- **核心哲学**：「你只负责剪藏，LLM 负责理解和沉淀」—— 知识「编译一次、持续维护」而非「每次查询重新推导」
- **三层架构**：Raw 层（人类拥有，不可变）/ Wiki 层（LLM 完全拥有）/ Outputs 层（生成产物）
- **5 条核心原则**：Raw 层不可变、Wiki LLM 完全拥有、输出持久化、矛盾显式标注、操作记日志
- **6 大操作**：INGEST（摄入 11 步流程含 SHA-256）、QUERY（溯源到 sources 页）、LINT（9 项检查）、REFLECT（四阶段含反向检验）、MERGE（去重含跨语言流程）、ADD-QUESTION
- **Confidence 分级**：1 来源→low、3+来源→medium、5+来源且无矛盾→候选 high（需用户确认）
- **Wikilink 铁律**：英文小写连字符 slug，中文名称写入 aliases 字段
- **系统文件隔离**：log/index/overview/QUESTIONS.md + outputs/ 下文件均含 graph-excluded: true
- **搭建步骤**：Bootstrap → 标定 2-3 篇 → 全系统 Audit → Obsidian Web Clipper 配置

## Concepts Extracted

- [[llm-wiki-methodology]] — Karpathy LLM Wiki 方法论核心理念
- [[compile-once-maintain]] — 编译一次、持续维护的知识编译模式
- [[knowledge-confidence]] — 知识置信度分级管理
- [[echo-chamber-risk]] — 回音室风险与反向检验
- [[source-integrity]] — 来源完整性校验机制
- [[knowledge-graph-isolation]] — 知识图谱隔离策略

## Entities Extracted

- [[andrej-karpathy]] — 人物：LLM Wiki 概念的原创者
- [[obsidian]] — 工具：笔记管理应用
- [[obsidian-web-clipper]] — 工具：浏览器剪藏扩展
- [[claude-code]] — 工具：Anthropic CLI 交互式编程工具
- [[qmd]] — 工具：本地 Markdown 搜索引擎

## Contradictions

无。本文为教程性文档，不与其他来源构成矛盾。

## My Notes

该文件是知识库本身的搭建指南，描述的规则与我们当前使用的 CLAUDE.md 基本一致。部分细节（如 lint.py 原文描述为 6 项检查，但实际已升级为 9 项）存在版本差异，以实际脚本为准。
