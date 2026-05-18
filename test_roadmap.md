# テスト拡張ロードマップ

## テストレベルの全体像

```
E2E テスト          Playwright でブラウザ操作を自動化
      ↑
UI テスト           Streamlit AppTest でウィジェット単位に検証
      ↑
結合テスト          複数モジュールを組み合わせて検証
      ↑
単体テスト          個別クラス・関数を独立して検証  ← Step 13（実装済み）
```

---

## Phase 1：単体テスト（Step 13・実装中）

### 対象ファイル

| ファイル | 内容 | ツール |
|---------|------|--------|
| `tests/unit/test_models.py` | Task 生成・Repository CRUD | pytest + AAA |
| `tests/unit/test_filters.py` | by_status / by_priority / combine | pytest |
| `tests/property/test_task_states.py` | ステータス遷移の全組み合わせ | Hypothesis |
| `tests/acceptance/features/task.feature` | ビジネス要件のシナリオ | pytest-bdd |

### 依存関係

```bash
uv add --dev pytest hypothesis pytest-bdd
```

---

## Phase 2：結合テスト

単体テストが通ったら、モジュールをまたいだ連携を確認します。

### 対象ファイル（新規作成）

```
tests/
  integration/
    __init__.py
    test_form_to_repository.py   # pydantic バリデーション → repository 保存
    test_filter_and_export.py    # filter → exporter の連携
```

### `test_form_to_repository.py` のイメージ

```python
# pydantic で検証したデータがそのまま repository に保存されるか
def test_validated_form_saves_to_repository():
    # Arrange
    repo = InMemoryTaskRepository()
    form = TaskCreateForm(
        project_id=1,
        title="結合テスト",
        status=TaskStatus.TODO,
        priority=Priority.HIGH,
        deadline=date(2026, 12, 31),
    )
    # Act
    task = Task(id=TaskId(1), **form.model_dump(), ...)
    repo.add_task(task)
    # Assert
    saved = repo.get_task(TaskId(1))
    assert saved.title == "結合テスト"
    assert saved.priority == Priority.HIGH
```

### `test_filter_and_export.py` のイメージ

```python
# フィルタした結果がエクスポートに正しく渡るか
def test_filtered_tasks_export_to_csv():
    tasks = [make_task(1, TaskStatus.TODO), make_task(2, TaskStatus.DONE)]
    filtered = by_status([TaskStatus.TODO])(tasks)
    csv_bytes = CsvExporter().export(filtered)
    content = csv_bytes.decode("utf-8")
    assert "TODO" in content
    assert "DONE" not in content
```

### 依存関係

追加不要（pytest のみで動く）

---

## Phase 3：UI テスト（Streamlit AppTest）

`streamlit.testing.v1.AppTest` を使って、ブラウザなしでウィジェットを操作します。

### 特徴

- ブラウザ不要・高速
- ウィジェットへの入力・ボタン押下を Python からシミュレート
- `st.session_state` の状態を検証できる

### 対象ファイル（新規作成）

```
tests/
  ui/
    __init__.py
    test_task_form_ui.py    # タスク登録フォームの動作
    test_task_list_ui.py    # タスク一覧・ステータス変更
    test_dashboard_ui.py    # KPI・グラフの表示
```

### `test_task_form_ui.py` のイメージ

```python
from streamlit.testing.v1 import AppTest

def test_form_renders_correctly():
    at = AppTest.from_file("pages/task_form.py")
    at.session_state["repo"] = InMemoryTaskRepository()
    at.run()
    assert not at.exception
    assert at.title[0].value == "タスク作成フォーム"

def test_empty_title_shows_error():
    at = AppTest.from_file("pages/task_form.py")
    at.session_state["repo"] = InMemoryTaskRepository()
    at.run()
    at.text_input[0].set_value("")   # タイトルを空に
    at.button[0].click().run()
    assert len(at.error) > 0         # エラーが表示されているか

def test_valid_submission_saves_task():
    at = AppTest.from_file("pages/task_form.py")
    repo = InMemoryTaskRepository()
    at.session_state["repo"] = repo
    at.run()
    at.text_input[0].set_value("UIテストタスク")
    at.button[0].click().run()
    assert len(repo.list_tasks()) == 1
    assert repo.list_tasks()[0].title == "UIテストタスク"
```

### `test_dashboard_ui.py` のイメージ

```python
def test_dashboard_shows_no_tasks_message():
    at = AppTest.from_file("pages/dashboard.py")
    at.session_state["repo"] = InMemoryTaskRepository()  # 空
    at.run()
    assert any("タスクがまだありません" in i.value for i in at.info)

def test_dashboard_shows_metrics():
    repo = InMemoryTaskRepository()
    repo.add_task(make_task(1, TaskStatus.DONE))
    repo.add_task(make_task(2, TaskStatus.TODO))
    at = AppTest.from_file("pages/dashboard.py")
    at.session_state["repo"] = repo
    at.run()
    metrics = [m.value for m in at.metric]
    assert 2 in metrics   # 総タスク数
    assert 1 in metrics   # 完了数
```

### 依存関係

```bash
# streamlit は既にインストール済みのため追加不要
```

---

## Phase 4：E2E テスト（Playwright）

実際にブラウザを起動して、ユーザー操作を自動化します。

### 特徴

- 実際の画面をブラウザで操作
- アプリを起動した状態でテスト
- 最もリアルだが最も遅い

### 対象ファイル（新規作成）

```
tests/
  e2e/
    __init__.py
    conftest.py              # アプリ起動の fixture
    test_task_workflow.py    # タスク登録 → 一覧確認 → ステータス変更
```

### `conftest.py` のイメージ

```python
import subprocess
import pytest
from playwright.sync_api import sync_playwright

@pytest.fixture(scope="session")
def streamlit_app():
    proc = subprocess.Popen(["uv", "run", "streamlit", "run", "main.py", "--server.port=8502"])
    import time; time.sleep(3)   # 起動待ち
    yield "http://localhost:8502"
    proc.terminate()
```

### `test_task_workflow.py` のイメージ

```python
def test_create_and_view_task(streamlit_app):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(f"{streamlit_app}/task_form")

        page.fill('input[aria-label="タイトル"]', "E2Eテストタスク")
        page.click("text=作成")
        page.wait_for_selector("text=作成されました")

        page.goto(f"{streamlit_app}/task_list")
        assert page.locator("text=E2Eテストタスク").is_visible()
        browser.close()
```

### 依存関係

```bash
uv add --dev playwright pytest-playwright
uv run playwright install chromium
```

---

## 全体の実装順序

```
Phase 1  単体テスト       pytest + Hypothesis + pytest-bdd    ← 現在地
   ↓
Phase 2  結合テスト       pytest のみ（追加依存なし）
   ↓
Phase 3  UI テスト        AppTest（追加依存なし）
   ↓
Phase 4  E2E テスト       Playwright（インストール必要）
```

---

## テストピラミッドと推奨カバレッジ

```
         /E2E\          少数・重要フロー3〜5本のみ
        /------\
       / UI テスト\      画面ごとに正常系 + 異常系
      /------------\
     /  結合テスト  \    モジュール境界ごとに確認
    /----------------\
   /    単体テスト    \  ロジックの全分岐をカバー
  /====================\
```

下ほど速くて安く、上ほど現実に近い。単体 → 結合 → UI → E2E の順に増やすのが基本です。

---

## よくある詰まりポイント

| テスト種別 | 詰まりポイント | 対処法 |
|-----------|--------------|--------|
| AppTest | `session_state["repo"]` が KeyError | `at.session_state["repo"] = ...` を `at.run()` の前に設定 |
| AppTest | ウィジェットのインデックスがずれる | `at.text_input` は上から順に 0, 1, 2... と番号が振られる |
| Playwright | アプリ起動前にテストが走る | `conftest.py` で `time.sleep` または起動確認ループを入れる |
| Hypothesis | テストが遅い | `@settings(max_examples=50)` で例数を減らす |
