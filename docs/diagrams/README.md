# Диаграммы проекта «Уютная Петля»

В этой папке собраны графические материалы, сопровождающие курсовую работу:

- `database_schema.md` — ER-диаграмма моделей базы данных (Mermaid), дубликат из §2.2 курсовой работы.
- `database_schema.png` — PNG-рендер диаграммы для использования в презентации (если потребуется).

## Просмотр

ER-диаграмма написана на языке Mermaid и отрисовывается в:

- любом современном Markdown-редакторе с поддержкой Mermaid (VS Code + плагин, Obsidian, Typora);
- онлайн-редакторе <https://mermaid.live>;
- GitHub, GitLab, Bitbucket при просмотре `.md`-файлов в браузере.

## Рендер в PNG/SVG

Через [mermaid-cli](https://github.com/mermaid-js/mermaid-cli):

```bash
npm install -g @mermaid-js/mermaid-cli
mmdc -i database_schema.md -o database_schema.png -b transparent
```

Или через pandoc + фильтр mermaid-filter.
