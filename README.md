# i18n-copy-localizer

A Codex Skill for localizing Chinese product UI copy and i18n spreadsheets into natural English while preserving keys, source text, parameters, and table structure.

`i18n-copy-localizer` 是一个用于多语言文案本地化的 Codex Skill。它可以读取包含中文文案、多语言 Key、使用位置、文案类型等信息的 Excel/CSV 表格，将中文产品 UI 文案转化为更自然、更符合产品语境的英文表达，并且只新增或填充目标语言列，不修改原始 Key、中文内容和其他参数。

## Features

- 将中文产品 UI 文案本地化为英文，而不是机械直译。
- 根据页面、功能场景、文案类型优化表达。
- 支持标题、按钮、提示、错误、空状态、组件标签等常见 UI 文案。
- 支持 `.xlsx` 和 `.csv` 表格。
- 默认只新增或填充 `en` 列。
- 保留多语言 Key、中文源文案、原始参数、占位符和表格结构。
- 即使只有部分表头，也会尽量识别并处理。

## Supported Input

推荐表格包含以下列中的一部分：

| Column | Required | Description |
| --- | --- | --- |
| 中文内容 / 中文文案 / 文案 / 原文 | Yes | 中文源文案 |
| 多语言Key / key / id / stringId / messageId | No | 多语言资源 Key |
| 使用位置 / 页面 / page / screen / where | No | 文案出现的位置或页面 |
| 文案类型 / type / category | No | 标题、按钮、错误提示、组件提示等 |
| 备注 / 说明 / comment / note | No | 额外上下文 |

最少只需要能识别中文源文案列。没有 Key 时，Skill 会使用行号定位并回填翻译；没有使用位置或文案类型时，会根据中文内容、相邻行和可用上下文做保守判断。

## Installation

将本仓库中的 Skill 安装到 Codex 全局 skills 目录：

```bash
ln -s /path/to/this-repo/i18n-copy-localizer ~/.codex/skills/i18n-copy-localizer
```

如果你已经克隆到本机，可以替换为实际路径，例如：

```bash
ln -s /Users/kering/Documents/Skills/i18n-copy-localizer ~/.codex/skills/i18n-copy-localizer
```

安装后重启 Codex，让新 Skill 被加载。

## Usage

在 Codex 中使用：

```text
Use $i18n-copy-localizer 帮我把这个 Excel 里的中文文案转成英文，只新增 en 列，不要修改多语言 Key、中文内容和其他参数列。
```

也可以指定更具体的要求：

```text
Use $i18n-copy-localizer 将这个 i18n 表格本地化为英文。按钮文案尽量短，错误提示要自然，保留所有占位符，只新增 en 列。
```

## Helper Script

Skill 内置了一个辅助脚本，用于检查、抽取和回填表格内容。脚本不会自动翻译，只负责安全处理表格结构。

Inspect headers and sheets:

```bash
python i18n-copy-localizer/scripts/localize_table.py inspect input.xlsx
```

Extract rows for translation:

```bash
python i18n-copy-localizer/scripts/localize_table.py extract input.xlsx --output worklist.json --target-column en
```

Apply translations back to the spreadsheet:

```bash
python i18n-copy-localizer/scripts/localize_table.py apply input.xlsx --translations translations.json --output localized.xlsx --target-column en
```

Translations JSON example:

```json
{
  "translations": [
    {
      "row_index": 2,
      "key": "project.create",
      "en": "Create project"
    }
  ]
}
```

如果表格没有 Key，可以只使用 `row_index` 回填。

## Localization Principles

- Buttons should be short and action-oriented: `Save`, `Create`, `Retry`.
- Titles should be concise and scannable: `Order details`, `Permission settings`.
- Error messages should explain the problem and next action when possible.
- Empty states should describe the state and suggest the next useful action.
- Placeholders such as `{name}`, `{{count}}`, `%s`, `%d`, `<b>...</b>`, and `\n` must be preserved.
- Product names, API names, route names, enum values, and feature flags should not be translated unless they are clearly user-facing copy.

## Repository Structure

```text
i18n-copy-localizer/
├── SKILL.md
├── agents/
│   └── openai.yaml
├── references/
│   └── english-localization.md
└── scripts/
    └── localize_table.py
```

## Current Scope

This version focuses on Chinese to English product-copy localization. The workflow is designed so additional target languages can be added later using the same spreadsheet-preservation rules.
