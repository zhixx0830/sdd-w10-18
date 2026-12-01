"""0A 負責：資料存取層（repository.py）的測試。

上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
提示：sample_db 裡有 1 號雨傘（圖書館）、2 號水壺（餐廳）、3 號雨傘（教室）。
"""
import pytest

import repository


# ---------------- 範例（老師提供）----------------
def test_add_item_returns_new_id(db):
    assert repository.add_item(db, "雨傘", "圖書館", "黑傘") == 1


def test_get_item_not_found_returns_none(db):
    assert repository.get_item(db, 99) is None


# ---------------- 第一輪：請從這裡開始加 ----------------
def test_get_item_returns_expected_fields(sample_db):
    item = repository.get_item(sample_db, 2)
    assert item["category"] == "水壺"
    assert item["location"] == "餐廳"
    assert item["status"] == "待認領"
    assert item["claimer"] is None


def test_find_items_by_category_umbrella(sample_db):
    ids = [it["id"] for it in repository.find_items(sample_db, category="雨傘")]
    assert ids == [1, 3]


def test_mark_claimed_updates_status(sample_db):
    assert repository.mark_claimed(sample_db, 1, "王小明") is True
    item = repository.get_item(sample_db, 1)
    assert item["status"] == "已認領"
    assert item["claimer"] == "王小明"

# ---------------- 第二輪：邊界與錯誤情況 ----------------
# 抓 P-R2：已認領的物品，查詢待認領清單時不應再出現
def test_find_items_excludes_claimed(sample_db):
    repository.mark_claimed(sample_db, 1, "王小明")
    ids = [it["id"] for it in repository.find_items(sample_db)]
    assert ids == [2, 3]


# 抓 P-R3：同一件物品不能被重複標記為已認領，且原認領人不可被覆蓋
def test_mark_claimed_twice_fails(sample_db):
    assert repository.mark_claimed(sample_db, 1, "王小明") is True
    assert repository.mark_claimed(sample_db, 1, "李小華") is False
    assert repository.get_item(sample_db, 1)["claimer"] == "王小明"


# 邊界測試：認領不存在的編號應回傳 False
def test_mark_claimed_not_found_returns_false(sample_db):
    assert repository.mark_claimed(sample_db, 999, "王小明") is False


# 0A 想一想：測只給地點、同時給類別與地點、查無資料、以及不限條件查詢
@pytest.mark.parametrize("category, location, expected_ids", [
    (None, "餐廳", [2]),
    ("雨傘", "圖書館", [1]),
    ("雨傘", "餐廳", []),
    (None, None, [1, 2, 3]),
])
def test_find_items_filters(sample_db, category, location, expected_ids):
    ids = [
        it["id"]
        for it in repository.find_items(sample_db, category=category, location=location)
    ]
    assert ids == expected_ids


# 0A 想一想：測認領過多件、認領過一件與沒認領過的人之件數統計
def test_count_claimed_by_counts_per_claimer(sample_db):
    repository.mark_claimed(sample_db, 1, "王小明")
    repository.mark_claimed(sample_db, 2, "王小明")
    repository.mark_claimed(sample_db, 3, "李小華")
    assert repository.count_claimed_by(sample_db, "王小明") == 2
    assert repository.count_claimed_by(sample_db, "李小華") == 1
    assert repository.count_claimed_by(sample_db, "陳大文") == 0


# 抓 P-R1 與 0A 想一想：統計表須列出無物品的類別（如鑰匙），且正確計算總件數、待認領與已認領
def test_category_stats_includes_empty_and_claimed_counts(sample_db):
    repository.mark_claimed(sample_db, 1, "王小明")
    stats = {row["類別"]: row for row in repository.category_stats(sample_db)}
    assert "鑰匙" in stats
    assert stats["鑰匙"] == {"類別": "鑰匙", "總件數": 0, "待認領": 0, "已認領": 0}
    assert stats["雨傘"] == {"類別": "雨傘", "總件數": 2, "待認領": 1, "已認領": 1}