"""0B 負責：商業規則層（service.py）的測試。

上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
提示：service 的每個函式都回傳 {"ok": ..., "message": ..., "data": ...}，大多只要檢查 ["ok"]。
"""
import pytest
import repository as repo
from config import MAX_CLAIMS_PER_PERSON
import service


# ---------------- 範例（老師提供）----------------
def test_report_found_normal(db):
    assert service.report_found(db, "雨傘", "圖書館")["ok"] is True


@pytest.mark.parametrize("item_id, claimer, expected_ok", [
    (1, "王小明", True),      # 正常：認領 1 號
    (99, "王小明", False),    # 錯誤：沒有 99 號
])
def test_claim(sample_db, item_id, claimer, expected_ok):
    assert service.claim(sample_db, item_id, claimer)["ok"] is expected_ok


# ---------------- 第一輪：請從這裡開始加 ----------------
def test_report_found_creates_pending_item(db):
    res = service.report_found(db, "雨傘", "圖書館", "黑色折疊傘")
    assert res["ok"] is True
    assert res["data"]["id"] == 1
    item = repo.get_item(db, 1)
    assert item["category"] == "雨傘"
    assert item["location"] == "圖書館"
    assert item["status"] == "待認領"


def test_claim_nonexistent_item_fails(sample_db):
    res = service.claim(sample_db, 999, "王小明")
    assert res["ok"] is False
    assert "找不到" in res["message"]

# ---------------- 第二輪：邊界與錯誤情況 ----------------
def test_claim_exceeds_max_limit_fails(db):
    for i in range(MAX_CLAIMS_PER_PERSON + 1):
        repo.add_item(db, "雨傘", "圖書館", f"測試傘 {i + 1}")

    for item_id in range(1, MAX_CLAIMS_PER_PERSON + 1):
        assert service.claim(db, item_id, "王小明")["ok"] is True

    res = service.claim(db, MAX_CLAIMS_PER_PERSON + 1, "王小明")
    assert res["ok"] is False
    assert "上限" in res["message"]


def test_report_found_description_over_50_chars_fails(db):
    res = service.report_found(db, "雨傘", "圖書館", "藍" * 51)
    assert res["ok"] is False


def test_report_found_invalid_location_fails(db):
    res = service.report_found(db, "雨傘", "月球", "測試用")
    assert res["ok"] is False