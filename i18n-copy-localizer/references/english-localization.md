# English Product-Copy Localization Guide

## Goal

Produce English UI copy that feels written for the product, not translated from Chinese. Use any available key, page, feature, copy type, constraints, file name, and nearby rows to infer intent.

## Default Voice

- Natural, clear, and product-native.
- Friendly but not chatty unless the product context is clearly casual.
- Professional for enterprise/admin/financial/security flows.
- Direct for buttons, labels, errors, and settings.

Avoid filler such as "kindly", "please proceed to", "dear user", "warm reminder", "successfully completed successfully", or "whether or not".

## Copy-Type Rules

| Type | English pattern | Notes |
| --- | --- | --- |
| Page title | Short noun phrase or action phrase | "Order details", "Create campaign" |
| Section title | Scannable phrase | "Billing information", "Permission settings" |
| Button | Verb or verb phrase | "Save", "Add member", "View details" |
| Tab/menu | Noun phrase | "Overview", "Analytics", "Members" |
| Field label | Noun phrase | "Email address", "Start date" |
| Placeholder | Example or instruction without punctuation | "Enter a project name" |
| Tooltip/help | One short explanatory sentence | Avoid long instructions |
| Success toast | Result-first | "Changes saved" |
| Error | Problem plus action if known | "Upload failed. Try again." |
| Warning | Risk plus consequence/action | "Deleting this role will remove its permissions." |
| Empty state | State plus next useful action | "No projects yet. Create one to get started." |

## Length Guidance

- Buttons: usually 1-3 words.
- Tabs/menus/labels: usually 1-4 words.
- Titles: usually under 40 characters if possible.
- Tooltips/toasts: usually one sentence.
- Mobile or narrow components: prefer shorter synonyms.

If the spreadsheet includes max length, UI position, component type, or screenshot notes, obey those constraints before stylistic preference.

## Capitalization

- Use sentence case for most product UI: "Create project", "Payment method".
- Use title case only if the existing English columns or product style consistently use it.
- Keep acronyms uppercase: API, URL, ID, SMS, OTP.

## Localization Heuristics

- "确定" as a button is usually "OK" for confirmation dialogs, "Confirm" for irreversible actions, and "Save" when committing form edits.
- "取消" is "Cancel".
- "返回" is "Back".
- "查看" is "View" or "View details" depending on context.
- "管理" is "Manage" for actions and "Management" only for page/section nouns when natural.
- "配置" is often "Configure" as a button and "Settings" or "Configuration" as a title.
- "开启/关闭" are "Turn on/Turn off" for actions and "On/Off" for state.
- "启用/禁用" are "Enable/Disable" for features or accounts.
- "提交" is "Submit" for generic forms, but "Send", "Publish", "Create", or "Save" when the context is specific.
- "提示" should rarely be "Prompt"; prefer "Tip", "Notice", "Message", or omit it if it is only a label.

## Placeholders And Variables

Preserve placeholder syntax exactly. Make the English sentence fit around the token:

- `{count}个文件已上传` -> "{count} files uploaded"
- `确定删除{name}吗？` -> "Delete {name}?"
- `剩余%d天` -> "%d days remaining"

When grammar depends on count but plural resources are not available, choose neutral wording such as "{count} selected" or "{count} uploaded".

## Quality Checklist

Before finalizing:

1. The English copy matches the page/feature/action described by metadata.
2. It is not a literal Chinese sentence in English word order.
3. Buttons and labels are short enough for UI use.
4. Placeholders, line breaks, tags, and punctuation tokens are preserved.
5. Terminology is consistent across adjacent rows and related keys.
6. No original key, Chinese text, or metadata column was edited.
