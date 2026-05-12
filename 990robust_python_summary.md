# ロバストPython エッセンス集（〜14章）

> 復習用のチートシート。各章のポイントを最小限のコード例とともに一覧化しています。

---

## 目次

- [3章 型アノテーション](#3章-型アノテーション)
- [4章 型制約](#4章-型制約)
- [5章 コレクション型](#5章-コレクション型)
- [6章 型チェッカのカスタマイズ](#6章-型チェッカのカスタマイズ)
- [7章 実践的な型チェックの導入](#7章-実践的な型チェックの導入)
- [8章 列挙型](#8章-列挙型)
- [9章 データクラス](#9章-データクラス)
- [10章 クラス](#10章-クラス)
- [11章 インタフェースの定義](#11章-インタフェースの定義)
- [12章 部分型](#12章-部分型)
- [13章 プロトコル](#13章-プロトコル)
- [14章 pydanticによる実行時型チェック](#14章-pydanticによる実行時型チェック)
- [全体まとめ：使い分けチートシート](#全体まとめ使い分けチートシート)

---

## 3章 型アノテーション

### エッセンス
変数・引数・戻り値に型情報を付ける仕組み。実行時には影響しないが、**mypyなどの型チェッカ**が事前にバグを検出してくれる。

### 基本構文

```python
def add(x: int, y: int) -> int:
    return x + y

name: str = "Alice"
age: int = 30
```

### メリット

- **自動補完**が効く（IDEがエディタで型を理解できる）
- **型チェッカ**が事前にバグを検出
- **ドキュメントの代わり**になる（読みやすさUP）

### いつ使うべきか

- 公開API・ライブラリ → 必須レベル
- 業務コード → 推奨
- 使い捨てスクリプト → 任意

---

## 4章 型制約

### エッセンス
組み込みの型だけでは足りない場合、`typing` モジュールの型でより細かい制約を表現する。

### 各型の早見表

| 型 | 用途 | 例 |
|---|---|---|
| `Optional[X]` | XかNone | `Optional[str]` |
| `Union[X, Y]` | XかY | `Union[int, float]` |
| `Literal[...]` | 特定の値だけ | `Literal["GET", "POST"]` |
| `Annotated[X, ...]` | 型にメタデータを追加 | `Annotated[int, "0以上"]` |
| `NewType("Name", X)` | 既存の型から別物の型を作る | `UserId = NewType("UserId", int)` |
| `Final[X]` | 再代入禁止の定数 | `MAX: Final[int] = 100` |

### 代表コード

```python
from typing import Optional, Union, Literal, Annotated, NewType, Final

MAX_RETRY: Final[int] = 3
UserId = NewType("UserId", int)

def request(
    method: Literal["GET", "POST"],
    timeout: Annotated[int, "seconds"],
    user: Optional[UserId],
    size: Union[int, float],
) -> str:
    ...
```

### Python 3.10+ の現代的な書き方

```python
# 古い書き方             # 新しい書き方
Optional[str]      →    str | None
Union[int, float]  →    int | float
```

---

## 5章 コレクション型

### エッセンス
リスト・辞書・タプル・セットに型を付け、さらに**自分でカスタムコレクション**を作る方法を学ぶ。

### 基本のコレクション型

```python
names: list[str] = ["Alice", "Bob"]
ages: dict[str, int] = {"Alice": 30}
point: tuple[int, int] = (10, 20)
tags: set[str] = {"python", "robust"}
```

### TypedDict — キーごとに型が違う辞書

```python
from typing import TypedDict

class User(TypedDict):
    name: str
    age: int
    active: bool

alice: User = {"name": "Alice", "age": 30, "active": True}
```

### ジェネリクス — 任意の型を受け取るクラス

```python
from typing import TypeVar, Generic

T = TypeVar("T")

class Box(Generic[T]):
    def __init__(self, item: T):
        self.item = item

int_box = Box[int](42)
str_box = Box[str]("hello")
```

### 既存型のカスタマイズ

```python
# ❌ dict を直接継承（.get() などがオーバーライドされない）
class MyDict(dict): ...

# ✅ UserDict を継承
from collections import UserDict
class MyDict(UserDict): ...
```

### ABC で簡単にカスタムコレクション

```python
import collections.abc

class MySet(collections.abc.Set):
    # この3つだけ実装すればOK
    def __contains__(self, value): ...
    def __iter__(self): ...
    def __len__(self): ...
```

| ABC | 最低限実装するメソッド |
|---|---|
| `Set` | `__contains__`, `__iter__`, `__len__` |
| `Sequence` | `__getitem__`, `__len__` |
| `Mapping` | `__getitem__`, `__iter__`, `__len__` |

---

## 6章 型チェッカのカスタマイズ

### エッセンス
**mypy** を中心とした型チェッカの設定方法。プロジェクトに合わせて厳しさを調整する。

### mypy 設定例（pyproject.toml）

```toml
[tool.mypy]
strict = true                  # 全て厳しくチェック
disallow_untyped_defs = true   # 型なしの関数定義を禁止
warn_unused_ignores = true     # 不要な # type: ignore を警告
```

### 主なツール

| ツール | 特徴 |
|---|---|
| **mypy** | 標準。最も普及 |
| **Pyre** | Meta製、高速 |
| **Pyright** | Microsoft製、超高速、VSCode統合 |

### 高速化のコツ

- `--incremental` を使う（差分のみチェック）
- キャッシュを活用
- 大規模なら `dmypy`（デーモンモード）

---

## 7章 実践的な型チェックの導入

### エッセンス
既存のコードベースに型を**少しずつ**導入する戦略。

### 段階的導入のステップ

```
1. ペインポイントを特定
   バグが多い箇所、変更が頻繁な箇所から型を付ける

2. 戦略的にコード選択
   公開API > コア機能 > ユーティリティ の優先順

3. ツールの活用
   - MonkeyType: 実行時の型を自動推論
   - pytype: Google製の型推論ツール
```

### 段階的厳しさ

```toml
# 最初はゆるく
[tool.mypy]
ignore_missing_imports = true

# 慣れてきたら厳しく
[tool.mypy]
strict = true
```

---

## 8章 列挙型

### エッセンス
**決まった選択肢の集合**を型として表現する。

### Enum — 1つだけ選ぶ

```python
from enum import Enum, auto

class TrafficLight(Enum):
    RED = auto()
    YELLOW = auto()
    GREEN = auto()

light = TrafficLight.RED
```

### Flag — 複数組み合わせる

```python
from enum import Flag, auto

class Permission(Flag):
    READ = auto()
    WRITE = auto()
    EXECUTE = auto()

my_perm = Permission.READ | Permission.WRITE
print(Permission.READ in my_perm)  # True
```

### @unique — 重複防止

```python
from enum import Enum, unique

@unique
class Status(Enum):
    ACTIVE = 1
    INACTIVE = 2
    # PENDING = 1  # ← ValueError！
```

### 使い分け

| 場面 | 使うべきか |
|---|---|
| 曜日、信号の色、注文ステータス | ✅ Enum |
| 権限、フラグ、設定の組み合わせ | ✅ Flag |
| ユーザー入力、動的に増減する値 | ❌ 使わない |

---

## 9章 データクラス

### エッセンス
`__init__`, `__repr__`, `__eq__` を**自動生成**してくれるクラス。データを扱うクラスを楽に書ける。

### 基本

```python
from dataclasses import dataclass

@dataclass
class Book:
    title: str
    author: str
    pages: int

book = Book("Python本", "David", 700)
print(book)  # Book(title='Python本', author='David', pages=700)
```

### よく使うオプション

```python
@dataclass(
    frozen=True,    # イミュータブル化
    order=True,     # <, >, <=, >= を自動生成
)
class Product:
    price: int
    name: str

p1 = Product(100, "A")
p2 = Product(200, "B")
print(p1 < p2)  # True（priceで比較）
```

### 他のデータ型との比較

| 型 | 特徴 |
|---|---|
| `dict` | キーの型がバラバラでも入る、自由度高 |
| `TypedDict` | キーごとに型を指定、見た目は辞書 |
| `namedtuple` | 軽量、イミュータブル、簡易的 |
| `dataclass` | クラスの全機能が使える、推奨 |

---

## 10章 クラス

### エッセンス
**不変式（invariant）** をクラス内で守ることで、安全なオブジェクトを作る。

### 不変式とは

> オブジェクトの存在中、常に成り立つべき条件

例：「銀行口座の残高は常に0以上」

### カプセル化

```python
class BankAccount:
    def __init__(self, balance: int):
        if balance < 0:
            raise ValueError("残高は0以上")
        self._balance = balance   # アンダースコアで「内部用」を示す

    def deposit(self, amount: int) -> None:
        if amount < 0:
            raise ValueError("入金額は0以上")
        self._balance += amount

    @property
    def balance(self) -> int:
        return self._balance      # 読み取り専用
```

### アクセス保護のレベル

```python
self.x      # public（誰でもアクセス可）
self._x     # 慣習的な「内部用です」サイン
self.__x    # 名前マングリング（クラス外から見えにくく）
```

### @property の使いどころ

- 計算結果をプロパティとして返したい
- 値の変更時にバリデーションを入れたい
- 読み取り専用の属性にしたい

---

## 11章 インタフェースの定義

### エッセンス
利用者が**自然に使えるAPI**を設計するためのテクニック。

### 特殊メソッド（ダンダーメソッド）

| メソッド | 用途 |
|---|---|
| `__init__` | 初期化 |
| `__repr__` | デバッグ用文字列 |
| `__str__` | 人間用文字列 |
| `__eq__` | == 比較 |
| `__lt__`, `__gt__` | <, > 比較 |
| `__add__`, `__sub__` | +, - 演算 |
| `__len__` | len() |
| `__getitem__` | [] アクセス |
| `__contains__` | in 演算子 |
| `__iter__` | for 文 |
| `__call__` | 関数のように呼べる |

### コンテキストマネージャ（with文）

```python
class FileHandler:
    def __init__(self, path: str):
        self.path = path

    def __enter__(self):
        self.file = open(self.path)
        return self.file

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.file.close()

# 使い方
with FileHandler("data.txt") as f:
    content = f.read()
# 自動で close される
```

### 自然なインタフェースの原則

- **驚き最小の原則**：予想通りに動く
- **一貫性**：似た機能は似た名前
- **必要最小限**：公開メソッドを最小に

---

## 12章 部分型

### エッセンス
継承と置換可能性（**リスコフの置換原則**）を理解し、設計の良し悪しを判断する。

### リスコフの置換原則（LSP）

> 親クラスを使っている場所に、子クラスを入れても動作が破綻しないこと

```python
# ❌ 違反例
class Bird:
    def fly(self): ...

class Penguin(Bird):
    def fly(self):
        raise NotImplementedError  # 親の契約を破っている
```

### 継承 vs コンポジション

| 観点 | 継承 | コンポジション |
|---|---|---|
| 関係 | is-a | has-a |
| 結合度 | 強い | 弱い |
| 差し替え | 不可 | 実行時に可能 |
| テスト | やや難 | しやすい |

### 「迷ったらコンポジション」

```python
# ❌ 継承で機能を組み合わせると爆発する
class EmailUser(User): ...
class SMSUser(User): ...
class EmailAndSMSUser(User): ...

# ✅ コンポジションなら自由に組み合わせ可能
class User:
    def __init__(self, notifiers: list[Notifier]):
        self.notifiers = notifiers
```

---

## 13章 プロトコル

### エッセンス
**ダックタイピング**を型の世界に持ち込んだ仕組み。
継承せずに「このメソッドさえあればOK」という型を作れる。

### 基本

```python
from typing import Protocol

class Drawable(Protocol):
    def draw(self) -> None: ...

# Drawableを「継承しなくても」、drawメソッドがあればOK
class Circle:
    def draw(self) -> None:
        print("○")

class Square:
    def draw(self) -> None:
        print("□")

def render(obj: Drawable) -> None:
    obj.draw()

render(Circle())   # ✅
render(Square())   # ✅
```

### Protocol が解決する問題

```
継承 → 結合度が強い、後から型を合わせるのが大変
Union → 全パターンを列挙する必要がある
Any → 型チェックが効かない

→ Protocol なら「形さえ合えばOK」で柔軟
```

### 実行時チェック

```python
from typing import Protocol, runtime_checkable

@runtime_checkable
class Drawable(Protocol):
    def draw(self) -> None: ...

isinstance(Circle(), Drawable)  # True（実行時にチェック可能）
```

---

## 14章 pydanticによる実行時型チェック

### エッセンス
型アノテーションは**実行時には効かない**が、pydanticを使うと**実行時にバリデーション**してくれる。

### 基本

```python
from pydantic import BaseModel

class User(BaseModel):
    name: str
    age: int
    email: str

# 実行時にバリデーション！
user = User(name="Alice", age=30, email="alice@example.com")  # ✅
user = User(name="Alice", age="abc", email="alice@example.com")  # ❌ ValidationError
```

### バリデータ

```python
from pydantic import BaseModel, field_validator

class User(BaseModel):
    name: str
    age: int

    @field_validator("age")
    def age_must_be_positive(cls, v):
        if v < 0:
            raise ValueError("年齢は0以上")
        return v
```

### バリデーション vs パース

```
バリデーション
  → 値が正しいかチェック（変更しない）

パース
  → 値を正しい型に変換
  例: "30" → 30 に自動変換
```

```python
# pydanticは「パース」寄り
user = User(name="Alice", age="30")  # → age=30 に自動変換される
```

### 使いどころ

- **API のリクエスト/レスポンス**（FastAPIで標準採用）
- **設定ファイル**の読み込み
- **外部データ**のバリデーション
- **DBから取得したデータ**の整形

---

## 全体まとめ：使い分けチートシート

### 🎯 「こんなとき何を使う？」

| やりたいこと | 使うもの |
|---|---|
| 値があるかないか | `Optional[X]` または `X \| None` |
| 複数の型のどれか | `Union[X, Y]` または `X \| Y` |
| 特定の値だけ許可 | `Literal["a", "b"]` |
| 型にメモを付ける | `Annotated[X, "メモ"]` |
| 既存型から区別したい | `NewType("Name", X)` |
| 再代入禁止 | `Final[X]` |
| キーごとに型が違う辞書 | `TypedDict` |
| 任意の型を受け取るクラス | `Generic[T]` |
| dictをカスタマイズ | `UserDict` |
| カスタムコレクション | `collections.abc.*` |
| 固定の選択肢 | `Enum` |
| フラグの組み合わせ | `Flag` |
| データを持つクラス | `@dataclass` |
| 不変オブジェクト | `@dataclass(frozen=True)` |
| メソッドが揃っていればOK | `Protocol` |
| 実行時バリデーション | `pydantic.BaseModel` |

### 🎯 設計の判断基準

```
クラス設計
├─ 「is-a」関係が明確？ → 継承
├─ 「has-a」関係？     → コンポジション（推奨）
└─ 形だけ合えばOK？    → Protocol

データの扱い
├─ ただの構造体        → @dataclass
├─ キーアクセス重視    → TypedDict
├─ 不変オブジェクト    → frozen=True
└─ 外部データの検証    → pydantic

選択肢の表現
├─ 1つだけ選ぶ         → Enum
├─ 複数組み合わせる    → Flag
└─ 文字列リテラル制限  → Literal
```

### 🎯 開発の進め方（実務）

```
1. 型なしで動くコードを書く
   ↓
2. 型アノテーションを追加（mypyで検証）
   ↓
3. 必要に応じて pydantic で実行時検証
   ↓
4. テストを書く
   ↓
5. リファクタリングは型に守られて安全に
```

---

## 📌 学習のコツ

1. **コードを書きながら覚える**
   読むだけより、実際にmypyを走らせて型エラーを体験する

2. **段階的に厳しくする**
   最初から strict=true にしない。慣れてきてから厳しさを上げる

3. **実プロジェクトで使う**
   小さなスクリプトでもいいので、書いたコードに型を付ける習慣を

4. **ライブラリの型を真似る**
   標準ライブラリやFastAPIなどのコードを読んで「こう書くのか」を学ぶ

---

*このまとめは『ロバストPython』(O'Reilly Japan) の3〜14章のエッセンスを抽出したものです。詳細は原著をご参照ください。*
