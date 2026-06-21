# ER-диаграмма базы данных проекта «Уютная Петля»

Диаграмма описывает схему данных проекта «Уютная Петля», построенную на Django ORM 6.0.
Включены как собственные модели приложения `landing`, так и штатные модели
`django.contrib.auth` (User, Group, Permission) и модель `ContentType`, через которую
Django реализует обобщённые связи (GenericForeignKey).

## Описание сущностей

| Сущность | Назначение | Источник |
|---|---|---|
| `User` | Аутентификация и членство в группах | `django.contrib.auth.models.User` |
| `Group` | Именованное объединение пользователей (роль) | `django.contrib.auth.models.Group` |
| `Permission` | Право на операцию над конкретной моделью | `django.contrib.auth.models.Permission` |
| `ContentType` | Реестр моделей проекта (нужен для Permission и GenericForeignKey) | `django.contrib.contenttypes` |
| `Profile` | Неавторизационные данные пользователя (bio, phone, avatar) | `landing.models.Profile` |
| `PortfolioItem` | Работа в каталоге | `landing.models.PortfolioItem` |
| `PortfolioImage` | Фотография в галерее работы | `landing.models.PortfolioImage` |
| `Feedback` | Заявка клиента с трёхстадийным статусом | `landing.models.Feedback` |
| `Tag` | Тег для рубрикации работ | `taggit.models.Tag` |
| `TaggedItem` | Связь «многие ко многим» через GenericForeignKey | `taggit.models.TaggedItem` |

## Диаграмма (Mermaid)

```mermaid
erDiagram
    USER ||--o| PROFILE : "1 ↔ 0..1 (OneToOne)"
    USER ||--o{ PORTFOLIO_ITEM : "1 ↔ 0..N (creator)"
    USER }|--o{ USER_GROUPS : "M2M"
    GROUP }|--o{ USER_GROUPS : "M2M"
    GROUP }|--o{ GROUP_PERMISSIONS : "M2M"
    PERMISSION }|--o{ GROUP_PERMISSIONS : "M2M"
    USER }|--o{ USER_USER_PERMISSIONS : "M2M (индивидуальные права)"
    PERMISSION }|--o{ USER_USER_PERMISSIONS : "M2M"
    CONTENT_TYPE ||--o{ PERMISSION : "1 ↔ 0..N (FK content_type)"
    CONTENT_TYPE ||--o{ TAGGED_ITEM : "1 ↔ 0..N (GenericFK)"
    PORTFOLIO_ITEM ||--o{ PORTFOLIO_IMAGE : "1 ↔ 0..N (FK item)"
    PORTFOLIO_ITEM }|--o{ TAGGED_ITEM : "1 ↔ 0..N (GenericFK object_id)"
    TAG ||--o{ TAGGED_ITEM : "1 ↔ 0..N (FK tag)"

    USER {
        int id PK
        string username "unique"
        string password "hashed"
        string email
        bool is_staff "доступ к /admin/"
        bool is_superuser "обход всех проверок"
        bool is_active
        datetime last_login
        datetime date_joined
    }

    GROUP {
        int id PK
        string name "unique (Creators / Moderators / Admins)"
    }

    PERMISSION {
        int id PK
        string name "human-readable"
        string codename "add_/change_/delete_/view_/moderate_/publish_/change_feedback_status_"
        int content_type_id FK
    }

    CONTENT_TYPE {
        int id PK
        string app_label "landing"
        string model "portfolioitem / feedback / ..."
    }

    PROFILE {
        int id PK
        int user_id FK,UK "OneToOne → User"
        text bio "blank=True"
        string phone "max_length=20"
        string avatar "ImageField, upload_to=avatars/"
    }

    PORTFOLIO_ITEM {
        int id PK
        string title "max_length=200"
        text description
        datetime created_at "auto_now_add=True"
        int creator_id FK "→ User, on_delete=SET_NULL, NULLABLE"
    }

    PORTFOLIO_IMAGE {
        int id PK
        int item_id FK "→ PortfolioItem, on_delete=CASCADE"
        string image "ImageField, upload_to=portfolio_photos/"
        bool is_main "default=False"
    }

    FEEDBACK {
        int id PK
        string name "max_length=100, editable=False"
        string email "EmailField, editable=False"
        string phone "max_length=20, editable=False"
        text message "editable=False"
        datetime created_at "auto_now_add=True"
        string status "NEW | REVIEWED | COMPLETED (TextChoices)"
    }

    TAG {
        int id PK
        string name
        string slug "unique"
    }

    TAGGED_ITEM {
        int id PK
        int tag_id FK "→ Tag"
        int content_type_id FK "→ ContentType (идентифицирует модель)"
        int object_id "ID целевого объекта (GenericForeignKey)"
    }

    USER_GROUPS {
        int user_id PK,FK
        int group_id PK,FK
    }

    GROUP_PERMISSIONS {
        int group_id PK,FK
        int permission_id PK,FK
    }

    USER_USER_PERMISSIONS {
        int user_id PK,FK
        int permission_id PK,FK
    }
```

## Пояснения к связям

1. **User ↔ Profile (1 ↔ 0..1, OneToOne)** — каждый пользователь имеет ровно один профиль,
   но профиль может отсутствовать у пользователя, созданного до введения модели Profile.
   На уровне приложения целостность поддерживается через сигнал `post_save` →
   `ensure_profile_and_creator_group`, который автоматически создаёт Profile при создании User.

2. **User ↔ PortfolioItem (1 ↔ 0..N, creator)** — каждая работа может быть связана
   с пользователем-мастером (creator). Связь реализована через `ForeignKey(User, on_delete=SET_NULL)`,
   что позволяет сохранить работу в каталоге при удалении её автора. Поле `creator_id`
   допускает `NULL`, поэтому в ER-диаграмме кардинальность со стороны PortfolioItem — `o{`.

3. **PortfolioItem ↔ PortfolioImage (1 ↔ 0..N)** — каждая работа может включать
   произвольное количество изображений. Связь через `ForeignKey(PortfolioItem, on_delete=CASCADE)`,
   `related_name='images'`. На уровне СУБД наложено ограничение
   `UniqueConstraint(fields=['item'], condition=Q(is_main=True))` — оно
   гарантирует, что у каждой работы не более одного «главного» изображения.

4. **PortfolioImage** содержит две важные характеристики: путь загрузки
   `upload_to='portfolio_photos/'` (определяется в `ImageField`) и флаг `is_main`.
   При создании новой главной фотографии предыдущая должна быть снята с отметки
   (правило поддерживается на уровне кода приложения, а не ORM/SQL).

5. **User ↔ Group ↔ Permission (M2M)** — ядро штатного RBAC Django. Связи реализованы
   через три явные таблицы-связки (на диаграмме показаны пунктирными блоками):
   - `User ↔ Group` через `User.groups`;
   - `Group ↔ Permission` через `Group.permissions`;
   - `User ↔ Permission` через `User.user_permissions` (индивидуальные права).

6. **Permission ↔ ContentType (FK)** — каждое разрешение привязано к конкретной
   модели через `ContentType`. Это позволяет Django при проверке
   `user.has_perm('landing.delete_portfolioitem')` убедиться, что разрешение
   `delete_portfolioitem` соответствует именно модели `landing.PortfolioItem`.

7. **PortfolioItem ↔ Tag (M2M через GenericForeignKey)** — теги реализованы
   через пакет `django-taggit`. Связь «обобщённая»:
   - таблица `Tag` хранит уникальные имена тегов;
   - таблица `TaggedItem` содержит три поля: `tag_id` (FK → Tag),
     `content_type_id` (FK → ContentType) и `object_id` (ID целевого объекта).
   - Для каждого `TaggedItem` Django ORM создаёт «виртуальное» `GenericForeignKey`,
     которое по паре `(content_type_id, object_id)` находит целевой объект
     (в проекте — `PortfolioItem`). Этот подход позволяет привязывать теги
     к моделям разных приложений без дублирования инфраструктуры.

8. **Feedback** — самостоятельная сущность без явных FK. Клиентские поля
   (`name`, `email`, `phone`, `message`) помечены `editable=False`, а редактируемым
   остаётся только `status`, что отражено в дизайне модели и служит примером
   soft-формализации бизнес-инварианта.

## Сводная таблица индексов и ограничений

| Таблица | Индекс / Ограничение | Тип | Назначение |
|---|---|---|---|
| `auth_user` | `username` | UNIQUE | Идентификация пользователя |
| `auth_user` | `id` | PK | Первичный ключ |
| `auth_group` | `name` | UNIQUE | Имя роли (Creators / Moderators / Admins) |
| `auth_permission` | `(content_type_id, codename)` | UNIQUE | Уникальность разрешения по модели |
| `landing_profile` | `user_id` | UNIQUE, FK | OneToOne на User |
| `landing_portfolioitem` | `creator_id` | FK, INDEX | Связь с User (NULLABLE) |
| `landing_portfolioimage` | `(item_id) WHERE is_main=True` | UNIQUE PARTIAL INDEX | Только одна главная фотография |
| `taggit_tag` | `name` / `slug` | UNIQUE | Уникальность тега |
| `taggit_taggeditem` | `(content_type_id, object_id, tag_id)` | UNIQUE | Без дубликатов связей |
| `landing_feedback` | `created_at` | INDEX (DSC) | Сортировка Meta.ordering |

## Сценарии использования диаграммы

- **§2.2 курсовой работы** — иллюстрация модельного слоя сразу после таблицы 2.2.
- **Защита курсовой работы** — раздаточный материал при ответах на вопросы
  о связях между моделями.
- **Документация для новых разработчиков** — единая точка входа в понимание схемы данных.
- **Презентация проекта** — после рендера в PNG через `mermaid-cli`.
