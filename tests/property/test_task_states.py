import hypothesis.strategies as st
import pytest
from hypothesis import given, settings

from domain.enums import TaskStatus
from domain.models import TaskId
from domain.repository import VALID_TRANSITIONS, InMemoryTaskRepository
from tests.unit.test_models import make_task

# uv run pytest tests/property/ -v
#   ① pyproject.toml に pytest・hypothesis・pytest-bdd を追加
#   ② make_task() ヘルパーを書いてテストが通るか確認
#   ③ test_models.py の正常系 → 異常系の順に追加
#   ④ test_filters.py でフィルタの組み合わせを確認
#   ⑤ Hypothesis は③が終わってから
#   ⑥ Gherkin は最後（pytest-bdd のステップ実装が必要）
# 規模なTODOアプリであればHypothesisはステータス遷移ルールのテストに効果的、Gherkinは仕様書管理の需要がなければオーバースペックになりやすいです。

# Hypothesis が from_status × to_status の組み合わせを50パターン自動生成し、各パターンで：

#   (TODO → IN_PROGRESS)   → is_valid=True  → 成功することをassert
#   (TODO → TODO)          → is_valid=False → ValueError が出ることをassert
#   (DONE → IN_PROGRESS)   → is_valid=False → ValueError が出ることをassert
#   ...（50パターン自動生成）

#   TaskStatus が5種類なので全組み合わせは 5×5=25通り、max_examples=50 あればほぼ全組み合わせが網羅されます。


@given(
    from_status=st.sampled_from(TaskStatus),
    to_status=st.sampled_from(TaskStatus),
)
@settings(max_examples=50)  # テストケースの最大数を指定（デフォルトは100）
def test_status_transition_rules(from_status, to_status):
    repo = InMemoryTaskRepository()
    repo.add_task(make_task(status=from_status))

    is_valid = to_status in VALID_TRANSITIONS[from_status]

    if is_valid:
        repo.update_status(TaskId(1), to_status)
        result = repo.get_task(TaskId(1))
        assert result is not None
        assert result.status == to_status
    else:
        with pytest.raises(ValueError):
            repo.update_status(TaskId(1), to_status)
