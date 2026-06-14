# Personal Knowledge Base User Guide

## 系统概述

本知识库基于 Karpathy LLM Wiki 思路构建，采用三层架构：

1. **Raw 层**（`raw/`）：你（人类）拥有的原始资料，LLM 只读不写
2. **Wiki 层**（`wiki/`）：LLM 拥有完整读写权限的结构化知识图谱
3. **Outputs 层**（`outputs/`）：生成产物

## 使用方式

### 摄入新资料
对 LLM 说「ingest」、「摄入」或「处理这个」，并指定 `raw/` 中的文件路径。

### 查询知识库
直接提问即可，LLM 会自动搜索知识库回答。也可以说「根据我的知识库」。

### 运行健康检查
说「lint」、「检查」或「健康检查」。

### 综合分析
说「reflect」、「综合分析」或「发现规律」。

### 合并/去重
说「merge」或「去重」，LLM 会先与你确认方案。

### 添加问题
说「我想搞清楚xxx」、「add question」或「记录一个问题」。

## 目录结构

```
knowledge-base/
├── raw/
│   ├── articles/    # 网页文章/博客正文
│   ├── clippings/   # 片段/摘录
│   ├── images/      # 图片文件
│   ├── pdfs/        # PDF 文档
│   ├── notes/       # 手写笔记/临时记录
│   └── personal/    # 个人撰写的文章/思考
├── wiki/
│   ├── sources/     # 来源页面
│   ├── concepts/    # 概念页面
│   ├── entities/    # 实体页面
│   ├── synthesis/   # 综合分析
│   ├── templates/   # 页面模板
│   ├── outputs/     # 输出产物
│   ├── index.md     # 知识库索引
│   ├── log.md       # 操作日志
│   ├── overview.md  # 健康仪表盘
│   └── QUESTIONS.md # 问题追踪
├── outputs/         # 生成产物
├── scripts/
│   └── lint.py      # 健康检查脚本
├── CLAUDE.md        # LLM 行为契约
└── USER_GUIDE.md    # 本文件
```

## 重要规范

- Wikilink 必须使用英文小写连字符 slug：`[[value-investing]]` ✅
- 中文名称写入 frontmatter 的 `aliases` 字段
- concept 页正文首行用「中文名（English Name）」格式
- 系统文件不参与知识图谱（`graph-excluded: true`）

详细规范参见 `CLAUDE.md`。
