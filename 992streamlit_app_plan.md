# ロバストPython 実践Streamlitアプリ 実装計画

## テーマ：タスク・プロジェクト管理アプリ「RobustTask」

ロバストPythonの各章で学ぶ設計技法を、**タスク管理ドメイン**に自然に当てはめて実装する。
「動くが壊れやすいコード」→「型安全で変更に強いコード」への進化を体験することが目的。

---

## アプリ概要

- プロジェクトとタスクを登録・管理する
- タスクにステータス・優先度・担当者・期限を持たせる
- ダッシュボードで進捗を可視化する
- CSVやJSONへのエクスポート機能を持つ

---

## 技術スタック

| ツール | 役割 |
|--------|------|
| Python 3.11+ | メイン言語 |
| Streamlit | UI |
| pydantic v2 | 入力バリデーション |
| pandas | データ操作・集計 |
| plotly | グラフ描画 |
| pytest + Hypothesis | テスト |
| pylance | 静的型チェック（VS Code 拡張） |
| ruff | リンター・フォーマッター |
| behave | 受け入れテスト |

---

## 章と機能のマッピング

| 章 | 概念 | RobustTaskでの実装箇所 |
|----|------|----------------------|
| 3章 | 型アノテーション | 全関数・メソッドに型アノテーション必須 |
| 4章 | Optional / Union / Literal / NewType | `deadline: Optional[date]`, `TaskId = NewType("TaskId", int)` |
| 5章 | コレクション型 / TypedDict | `list[Task]`, `dict[ProjectId, list[Task]]` |
| 8章 | Enum | `TaskStatus`, `Priority`, `ExportFormat` |
| 9章 | データクラス | `Task`, `Project`, `Member` |
| 10章 | クラスと不変式 | `TaskRepository`（不正な状態遷移を防ぐ） |
| 11章 | インタフェース設計 | `__str__`, `__len__`, コンテキストマネージャ |
| 12章 | 部分型・継承 | `BaseStorage` → `InMemoryStorage` / `FileStorage` |
| 13章 | プロトコル | `Exportable`, `Filterable`, `Sortable` |
| 14章 | pydantic | フォーム入力のバリデーション (`TaskCreateForm`) |
| 15章 | 開放閉鎖の原則 | エクスポート形式をプラグインとして追加できる設計 |
| 16章 | 依存関係 | ストレージ層をDIで差し替え可能に |
| 17章 | コンポーザビリティ | フィルタ関数の組み合わせ (`filter_by_status & filter_by_priority`) |
| 18章 | イベント駆動 | ステータス変更時にObserverへ通知 |
| 19章 | プラガブル | エクスポーター・フィルタを差し込み可能な設計 |
| 20章 | 静的解析 | pylance の型チェック設定、`ruff` の設定 |
| 21章 | テスト戦略 | AAAパターンでpytestを書く |
| 22章 | 受け入れテスト | behaveでシナリオテスト |
| 23章 | プロパティベーステスト | Hypothesisでタスク状態遷移を検証 |

---

## ファイル構成

```
robust_task/
├── app.py                  # Streamlitエントリポイント
├── domain/
│   ├── __init__.py
│   ├── enums.py            # TaskStatus, Priority, ExportFormat
│   ├── models.py           # Task, Project, Member (dataclass)
│   ├── repository.py       # TaskRepository (クラスと不変式)
│   └── events.py           # イベント定義・Observerパターン
├── protocols/
│   ├── __init__.py
│   ├── exportable.py       # Exportableプロトコル
│   └── filterable.py       # FilterableプロトコL
├── storage/
│   ├── __init__.py
│   ├── base.py             # BaseStorage (ABC or Protocol)
│   ├── memory.py           # InMemoryStorage
│   └── file.py             # FileStorage (JSON/CSV)
├── exporters/
│   ├── __init__.py
│   ├── csv_exporter.py
│   └── json_exporter.py
├── filters/
│   ├── __init__.py
│   └── task_filters.py     # コンポーザブルなフィルタ関数群
├── schemas/
│   ├── __init__.py
│   └── forms.py            # pydantic バリデーションモデル
├── pages/
│   ├── dashboard.py        # 進捗ダッシュボード
│   ├── task_list.py        # タスク一覧・操作
│   └── settings.py         # 設定画面
├── tests/
│   ├── unit/
│   │   ├── test_models.py
│   │   └── test_filters.py
│   ├── property/
│   │   └── test_task_states.py   # Hypothesis
│   └── acceptance/
│       └── features/task.feature  # behave
├── pyproject.toml
└── pyrightconfig.json
```

---

## 実装フェーズ

### Phase 1：ドメインモデルの構築（8〜10章）

**目標：** 型安全なデータ構造を作る

1. `enums.py` に `TaskStatus`, `Priority` を定義する
   - `TaskStatus`: `TODO | IN_PROGRESS | REVIEW | DONE | CANCELLED`
   - `Priority`: `LOW | MEDIUM | HIGH | CRITICAL`
   - ヒント: `auto()` を使うと値の重複を避けられる（8章）

2. `models.py` に `Task`, `Project` を `@dataclass` で定義する
   - `frozen=True` のイミュータブル版と通常版を両方試してみる（9章）
   - `TaskId = NewType("TaskId", int)` で意味のある型を作る（4章）
   - ヒント: `field(default_factory=list)` でミュータブルなデフォルト値を扱う

3. `repository.py` に `TaskRepository` を実装する
   - 不正なステータス遷移（例: `DONE → TODO`）を `__setattr__` やメソッドで防ぐ（10章）
   - ヒント: 許可された遷移をdictで定義すると拡張しやすい

---

### Phase 2：インタフェースとプロトコルの設計（11〜13章）

**目標：** 疎結合な設計にする

1. `__str__`, `__repr__`, `__len__` を `Task`, `Project` に実装する（11章）
   - Streamlitのselectboxに表示する際に活きてくる

2. `Exportable` プロトコルを定義する（13章）
   ```
   class Exportable(Protocol):
       def export(self, tasks: list[Task]) -> str: ...
   ```
   - `CSVExporter`, `JSONExporter` はこのプロトコルを構造的部分型として満たす
   - ヒント: `runtime_checkable` を使うと `isinstance()` チェックが可能になる

3. `BaseStorage` を `Protocol` か `ABC` で定義する（12章）
   - `InMemoryStorage`（テスト用）と `FileStorage`（本番用）を実装
   - `TaskRepository` は `BaseStorage` に依存し、具体実装には依存しない

---

### Phase 3：入力バリデーション（14章）

**目標：** ユーザー入力を安全に受け取る

1. `schemas/forms.py` に pydantic モデルを定義する
   ```
   class TaskCreateForm(BaseModel):
       title: str
       priority: Priority
       deadline: Optional[date] = None
   ```
   - `@field_validator` でタイトルの空文字チェック、期限の過去日チェックを実装
   - ヒント: Streamlitのフォームからdictで受け取り `TaskCreateForm(**data)` でバリデート

2. バリデーションエラーを `st.error()` でユーザーにフィードバックする

---

### Phase 4：コンポーザブルなフィルタ（17章）

**目標：** 小さな関数を組み合わせてフィルタを作る

1. `filters/task_filters.py` に純粋関数のフィルタを定義する
   ```
   def by_status(status: TaskStatus) -> Callable[[Task], bool]: ...
   def by_priority(priority: Priority) -> Callable[[Task], bool]: ...
   def combine(*filters) -> Callable[[Task], bool]: ...
   ```

2. Streamlitのサイドバーで複数フィルタを選択 → `combine()` で合成して適用
   - ヒント: `functools.reduce` と `operator.and_` の組み合わせが有効

---

### Phase 5：イベント駆動とプラガブル設計（18〜19章）

**目標：** ステータス変更を拡張可能にする

1. `events.py` に `TaskStatusChangedEvent` を定義し、Observerパターンで通知する
   - 通知先の例: ログ出力、Streamlitの `st.toast()` 表示

2. エクスポーターをStrategyパターンで差し替え可能にする
   - `ExportFormat` Enumをキーにして、エクスポーターをdictで管理（19章）

---

### Phase 6：静的解析・テストの整備（20〜24章）

**目標：** セーフティネットを作る

1. `pyrightconfig.json` に `typeCheckingMode: "strict"` を設定し、pylance の型エラーをゼロにする（6・20章）
2. `pyproject.toml` の `[tool.ruff]` セクションに ruff の設定を追加する
3. `tests/unit/` にAAAパターンでpytestを書く（21章）
4. `tests/property/` にHypothesisでステータス遷移のプロパティテストを書く（23章）
   - ヒント: `@given(st.sampled_from(TaskStatus))` で列挙型をStrategyにできる
5. `tests/acceptance/features/task.feature` にGherkin記法でシナリオを書く（22章）

---

### Phase 7：Streamlit UIの組み立て

**目標：** 各モジュールをUIに接続する

1. `pages/dashboard.py`：plotlyで進捗グラフ（ステータス別・優先度別の円グラフ、期限カレンダー）
2. `pages/task_list.py`：サイドバーフィルタ + `st.data_editor` でインライン編集
3. `app.py`：`st.navigation` でマルチページ構成

---

## 開発のヒント集

### 型アノテーション
- `from __future__ import annotations` をファイル先頭に書くと前方参照が楽になる
- `TypeAlias` で複雑な型に名前をつける（例: `TaskFilter: TypeAlias = Callable[[Task], bool]`）

### Streamlitとpydantic
- `st.session_state` にpydanticモデルをそのまま入れると `json()` でシリアライズしやすい
- `ValidationError` の `.errors()` メソッドでフィールドごとのエラーを取り出せる

### テスト
- `InMemoryStorage` をフィクスチャにすると、ファイルIOなしで高速にテストできる
- HypothesisはCIで回すと毎回異なる入力を試してくれる

### Streamlit特有の注意
- `st.session_state` を使う箇所は `TypedDict` か `dataclass` で型を定義しておくとバグが減る
- フォームの `on_change` コールバックは型が曖昧になりがち → pydanticでバリデーションを挟む

---

## 実装の優先順位（最小動作版を早く作るなら）

1. Phase 1（Enum + Dataclass）
2. Phase 3（pydantic フォーム）
3. Phase 7（Streamlit UI の最小構成）
4. Phase 2（Protocol/Storage）
5. Phase 4（フィルタ）
6. Phase 5（イベント）
7. Phase 6（テスト・静的解析）
