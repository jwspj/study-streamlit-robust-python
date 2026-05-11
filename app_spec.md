# RobustTask アプリ仕様書

## アプリ概要

プロジェクトとタスクを管理する Web アプリ。  
「ロバストPython」の設計技法を段階的に適用しながら実装することで、  
コードがどう変わるかを体感することを目的とする。

---

## 画面一覧

| 画面 | URL パス | 説明 |
|------|----------|------|
| ダッシュボード | `/` | 全体の進捗サマリー・グラフ |
| タスク一覧 | `/tasks` | フィルタ・ソート・インライン編集 |
| タスク登録 | `/tasks/new` | 新規タスク作成フォーム |
| プロジェクト管理 | `/projects` | プロジェクトの作成・編集 |

---

## 画面遷移図

```mermaid
flowchart TD
    A([アプリ起動]) --> B[ダッシュボード]

    B --> C[タスク一覧]
    B --> D[プロジェクト管理]

    C --> E[タスク登録フォーム]
    C --> F[タスク詳細・編集]
    C --> G[CSVエクスポート]
    C --> H[JSONエクスポート]

    E -->|登録成功| C
    E -->|バリデーションエラー| E

    F -->|ステータス変更| C
    F -->|削除| C

    D --> I[プロジェクト登録フォーム]
    I -->|登録成功| D

    style A fill:#4CAF50,color:#fff
    style E fill:#2196F3,color:#fff
    style I fill:#2196F3,color:#fff
    style G fill:#FF9800,color:#fff
    style H fill:#FF9800,color:#fff
```

---

## タスクのステータス遷移図

```mermaid
stateDiagram-v2
    [*] --> TODO : タスク登録

    TODO --> IN_PROGRESS : 作業開始
    TODO --> CANCELLED : キャンセル

    IN_PROGRESS --> REVIEW : レビュー依頼
    IN_PROGRESS --> TODO : 差し戻し
    IN_PROGRESS --> CANCELLED : キャンセル

    REVIEW --> DONE : 承認
    REVIEW --> IN_PROGRESS : 差し戻し

    DONE --> [*]
    CANCELLED --> [*]

    note right of DONE
        完了後は変更不可
        （不変式で保護）
    end note
```

---

## データモデル（ER 図）

```mermaid
erDiagram
    PROJECT {
        int id PK
        string name
        string description
        date created_at
    }

    TASK {
        int id PK
        int project_id FK
        string title
        string description
        string status
        string priority
        string assignee
        date deadline
        date created_at
        date updated_at
    }

    PROJECT ||--o{ TASK : "contains"
```

---

## 各画面の詳細仕様

### 1. ダッシュボード（`/`）

#### 表示内容
| エリア | 内容 | 使用コンポーネント |
|--------|------|------------------|
| KPI カード（上段） | 総タスク数 / 完了数 / 期限超過数 | `st.metric` |
| ステータス別円グラフ | TODO・進行中・レビュー中・完了・キャンセルの割合 | plotly pie |
| 優先度別棒グラフ | 優先度ごとのタスク数 | plotly bar |
| 直近期限リスト | 3日以内に期限のタスク上位5件 | `st.dataframe` |

#### 挙動
- データが0件のときは「タスクがまだありません」のメッセージを表示する
- プロジェクトをサイドバーで絞り込むと全グラフが連動して更新される

---

### 2. タスク一覧（`/tasks`）

#### フィルタ（サイドバー）
| フィルタ | 操作部品 | デフォルト |
|----------|----------|-----------|
| プロジェクト | multiselect | 全て |
| ステータス | multiselect | TODO・IN_PROGRESS・REVIEW |
| 優先度 | multiselect | 全て |
| 担当者 | selectbox | 全て |
| 期限 | date_input（範囲） | 無制限 |

#### 一覧表示
- `st.data_editor` でインライン編集可能
- ステータス列はセレクトボックスで直接変更できる
- **不正な遷移（例: DONE → TODO）を選ぼうとするとエラートーストを表示する**

#### 操作ボタン
| ボタン | 処理 |
|--------|------|
| ＋ 新規タスク | タスク登録画面へ遷移 |
| CSV でエクスポート | 現在のフィルタ結果を CSV でダウンロード |
| JSON でエクスポート | 現在のフィルタ結果を JSON でダウンロード |

---

### 3. タスク登録フォーム（`/tasks/new`）

#### 入力項目
| 項目 | 入力部品 | バリデーション |
|------|----------|--------------|
| タイトル | text_input | 必須・1〜100文字 |
| プロジェクト | selectbox | 必須 |
| 優先度 | radio | 必須（デフォルト: MEDIUM） |
| 担当者 | selectbox | 任意 |
| 期限 | date_input | 任意・今日以降のみ |
| 説明 | text_area | 任意・500文字以内 |

#### バリデーションの挙動（pydantic）
- 登録ボタンを押した瞬間に pydantic で一括バリデーション
- エラーがある項目の下に赤字でメッセージを表示
- 全項目が正常なら登録 → タスク一覧へリダイレクト → 成功トーストを表示

#### フォームの状態遷移

```mermaid
flowchart LR
    IDLE([入力中]) -->|登録ボタン| VALIDATING{pydantic\nバリデーション}
    VALIDATING -->|エラーあり| ERROR[エラー表示]
    ERROR --> IDLE
    VALIDATING -->|OK| SAVING[DB に保存]
    SAVING -->|成功| SUCCESS([タスク一覧へ])
    SAVING -->|例外| SAVEERR[エラートースト]
    SAVEERR --> IDLE
```

---

### 4. プロジェクト管理（`/projects`）

#### 表示内容
- プロジェクト一覧テーブル（名前・タスク数・完了率・作成日）
- 各行に「編集」「削除」ボタン

#### プロジェクト登録
- 名前（必須・最大50文字）と説明（任意）を入力して登録

---

## データフロー（アーキテクチャ全体）

```mermaid
flowchart TD
    subgraph UI["Streamlit UI (pages/)"]
        P1[dashboard.py]
        P2[task_list.py]
        P3[task_form.py]
    end

    subgraph Schemas["schemas/"]
        S1[TaskCreateForm\npydantic]
    end

    subgraph Domain["domain/"]
        D1[TaskRepository]
        D2[Task dataclass]
        D3[TaskStatus Enum]
        D4[EventBus]
    end

    subgraph Storage["storage/"]
        ST1[InMemoryStorage]
        ST2[FileStorage\nJSON]
    end

    subgraph Filters["filters/"]
        F1[by_status]
        F2[by_priority]
        F3[combine]
    end

    subgraph Exporters["exporters/"]
        E1[CSVExporter]
        E2[JSONExporter]
    end

    P3 -->|入力データ| S1
    S1 -->|バリデーション済みデータ| D1
    P2 -->|フィルタ条件| F3
    F1 & F2 --> F3
    F3 -->|フィルタ済みリスト| P2
    P1 & P2 --> D1
    D1 -->|状態変更通知| D4
    D4 -->|st.toast| UI
    D1 --> ST1
    D1 --> ST2
    P2 -->|エクスポート要求| E1 & E2
    D2 --> D1
    D3 --> D2
```

---

## 実装ステップ（取り組む順番）

各ステップは前のステップに依存しています。  
★ は「ここで初めてアプリが動く」マイルストーンです。

---

### Step 1：プロジェクトのセットアップ

**やること**
- `pyproject.toml` を作成して依存関係を定義する
- `uv` または `pip` でパッケージをインストールする
- `app.py` に `st.write("Hello")` だけ書いて起動確認する

**確認**
```
uv run streamlit run app.py
```

---

### Step 2：Enum の定義（8章）

**やること**
- `domain/enums.py` に `TaskStatus`, `Priority`, `ExportFormat` を書く
- Python REPL で各 Enum の値・比較・`list()` 変換を試す

**チェックポイント**
- `TaskStatus.TODO` にアクセスできるか
- `list(TaskStatus)` で全ステータスが取り出せるか

---

### Step 3：Dataclass でデータモデルを作る（9章）

**やること**
- `domain/models.py` に `Task`, `Project` を `@dataclass` で定義する
- `TaskId = NewType("TaskId", int)` を追加する

**チェックポイント**
- `Task(id=TaskId(1), title="テスト", ...)` でインスタンスを作れるか
- `frozen=True` にするとどこでエラーになるか確認する

---

### Step 4：ストレージと Repository の実装（10・12章）

**やること**
- `storage/memory.py` に `InMemoryStorage` を実装する（dictで管理）
- `domain/repository.py` に `TaskRepository` を実装する
- **不正なステータス遷移を `update_status()` メソッドで弾く**

**チェックポイント**
- タスクを追加・取得・更新・削除できるか
- `DONE → TODO` を試みると例外が出るか

---

### Step 5：pydantic バリデーションフォームの実装（14章）

**やること**
- `schemas/forms.py` に `TaskCreateForm(BaseModel)` を書く
- タイトル空文字・期限過去日のバリデーターを追加する

**チェックポイント**
- 空タイトルで `TaskCreateForm(title="", ...)` を呼ぶと `ValidationError` が出るか
- `.errors()` でエラー内容を取り出せるか

---

### ★ Step 6：タスク登録画面の実装（最初の動くUI）

**やること**
- `pages/task_form.py` に Streamlit フォームを作る
- `st.form` + `st.form_submit_button` を使う
- 送信時に `TaskCreateForm` でバリデーション → `TaskRepository` に保存

**チェックポイント**
- フォームに入力して登録できるか
- バリデーションエラーが画面に表示されるか

---

### ★ Step 7：タスク一覧画面の実装

**やること**
- `pages/task_list.py` に `st.data_editor` でタスク一覧を表示する
- セッションステートに `TaskRepository` のインスタンスを保持する
- ステータスをセレクトボックスで変更できるようにする

**チェックポイント**
- 登録したタスクが一覧に表示されるか
- ステータス変更が反映されるか
- 不正な遷移のときに `st.toast` でエラーが出るか

---

### ★ Step 8：ダッシュボード画面の実装

**やること**
- `pages/dashboard.py` に `st.metric` と plotly グラフを追加する
- `app.py` に `st.navigation` でマルチページ構成を組む

**チェックポイント**
- 3画面を行き来できるか
- タスクを追加するとグラフが更新されるか

---

### Step 9：フィルタのコンポーザビリティ（17章）

**やること**
- `filters/task_filters.py` に `by_status`, `by_priority`, `combine` を書く
- タスク一覧のサイドバーにフィルタUIを追加し、`combine()` で合成して適用する

**チェックポイント**
- ステータス + 優先度の複合フィルタが正しく動くか
- フィルタ条件を変えるとリストが即座に更新されるか

---

### Step 10：Protocol とエクスポーター（13・15・19章）

**やること**
- `protocols/exportable.py` に `Exportable` プロトコルを定義する
- `exporters/csv_exporter.py`, `json_exporter.py` を実装する
- `ExportFormat` Enum をキーにしたdictでエクスポーターを管理する（Strategy パターン）
- タスク一覧にエクスポートボタンを追加する（`st.download_button`）

**チェックポイント**
- CSV / JSON をダウンロードできるか
- 新しいエクスポート形式を追加するとき、既存コードを変更しなくて済むか

---

### Step 11：イベント駆動（18章）

**やること**
- `domain/events.py` に `TaskStatusChangedEvent` を定義する
- `EventBus` クラスでObserverパターンを実装する
- `TaskRepository.update_status()` でイベントを発火する
- `st.toast` で変更通知を表示するハンドラを登録する

**チェックポイント**
- ステータス変更時にトーストが表示されるか

---

### Step 12：静的解析の設定（6・20章）

**やること**
- `pyrightconfig.json` に `typeCheckingMode: "strict"` を設定して pylance の型エラーをゼロにする
- `pyproject.toml` の `[tool.ruff]` セクションに ruff の設定を追加する

```json
// pyrightconfig.json
{
  "typeCheckingMode": "strict",
  "pythonVersion": "3.11"
}
```

```toml
# pyproject.toml
[tool.ruff]
line-length = 88

[tool.ruff.lint]
select = ["E", "F", "I", "UP"]
```

**チェックポイント**
- VS Code のエディタ上で型エラー（赤波線）が出ないか
- `ruff check .` で警告が出ないか
- `ruff format .` でフォーマットが統一されるか

---

### Step 13：テストの整備（21〜24章）

**やること（この順番で）**

1. `tests/unit/test_models.py` に AAA パターンで基本テストを書く（21章）
2. `tests/unit/test_filters.py` にフィルタのテストを書く
3. `tests/property/test_task_states.py` に Hypothesis でステータス遷移テストを書く（23章）
4. `tests/acceptance/features/task.feature` に Gherkin シナリオを書く（22章）

**Hypothesis のヒント**
```python
# TaskStatus のランダムな遷移を生成して不正遷移が例外を出すか確認する
@given(
    from_status=st.sampled_from(TaskStatus),
    to_status=st.sampled_from(TaskStatus),
)
def test_invalid_transition_raises(from_status, to_status): ...
```

---

## 全ステップの依存関係

```mermaid
flowchart LR
    S1[Step1\nセットアップ] --> S2[Step2\nEnum]
    S2 --> S3[Step3\nDataclass]
    S3 --> S4[Step4\nStorage & Repository]
    S4 --> S5[Step5\npydantic]
    S5 --> S6[★Step6\nタスク登録UI]
    S4 --> S6
    S6 --> S7[★Step7\nタスク一覧UI]
    S7 --> S8[★Step8\nダッシュボード]
    S8 --> S9[Step9\nフィルタ]
    S9 --> S10[Step10\nエクスポーター]
    S10 --> S11[Step11\nイベント]
    S4 --> S12[Step12\n静的解析]
    S11 --> S13[Step13\nテスト]
    S12 --> S13

    style S6 fill:#4CAF50,color:#fff
    style S7 fill:#4CAF50,color:#fff
    style S8 fill:#4CAF50,color:#fff
```

---

## セッションステート設計

Streamlit では `st.session_state` がアプリ全体の状態置き場になる。  
型を明示した `TypedDict` で管理すると IDE 補完が効いて安全。

```python
# app_state.py
from typing import TypedDict
from domain.repository import TaskRepository

class AppState(TypedDict):
    repository: TaskRepository
    selected_project_id: int | None
    filter_statuses: list[TaskStatus]
    filter_priorities: list[Priority]
```

`st.session_state` の初期化は `app.py` の先頭で一度だけ行う。

---

## よくある詰まりポイントと対処法

| 詰まりポイント | 原因 | 対処法 |
|--------------|------|--------|
| フォームを送信するたびにデータが消える | session_state に保存していない | `st.session_state` にリポジトリを持たせる |
| `st.data_editor` の変更が反映されない | callback を設定していない | `on_change` で `session_state` を更新する |
| `frozen=True` の dataclass が更新できない | frozen は immutable | `dataclasses.replace()` で新しいインスタンスを作る |
| pylance が pydantic モデルの型を認識しない | 設定不足 | `pyrightconfig.json` に `"venvPath": "."` と `"venv": ".venv"` を追加する |
| Hypothesis テストが遅い | デフォルト設定 | `@settings(max_examples=50)` で例数を減らす |
