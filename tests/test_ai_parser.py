"""0C 負責：AI 解讀層（ai_parser.py）的測試。

這一層不呼叫真的 AI：直接把「AI 可能的回覆」交給 parse_reply()，檢查整理出來的欄位。
上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
"""
import pytest

import ai_parser


# ---------------- 範例（老師提供）----------------
def test_parse_standard_reply():
    result = ai_parser.parse_reply("登記|雨傘|圖書館", "我在圖書館撿到一把傘")
    assert result["action"] == "登記"
    assert result["category"] == "雨傘"


@pytest.mark.parametrize("reply, user_text, field, expected", [
    ("", "隨便說說", "action", "未知"),          # AI 沒回覆
])
def test_parse_reply_fields(reply, user_text, field, expected):
    assert ai_parser.parse_reply(reply, user_text)[field] == expected


# ---------------- 第一輪：請從這裡開始加 ----------------
def test_parse_claim_reply_takes_item_id_from_user_text():
    """案例 1：認領流程，編號要從使用者原話抓。"""
    result = ai_parser.parse_reply("認領|未知|未知", "我要認領 2 號")
    assert result["action"] == "認領"
    assert result["category"] == "未知"
    assert result["location"] == "未知"
    assert result["item_id"] == 2

# ---------------- 第二輪：邊界與錯誤情況 ----------------
@pytest.mark.parametrize("reply, expected", [
    ("查詢|水壺雨傘|教室", "水壺"),
    ("查詢|雨傘水壺|教室", "雨傘"),
])
def test_parse_multiple_categories(reply, expected):
    result = ai_parser.parse_reply(reply, "我在找東西")
    assert result["category"] == expected


# 邊界測試：兩位數編號與國字編號
@pytest.mark.parametrize("user_text, expected", [
    ("我要認領 12 號", 12),
    ("我要認領三號", None),
])
def test_parse_item_id_boundary(user_text, expected):
    result = ai_parser.parse_reply(
        "認領|未知|未知", user_text
    )
    assert result["item_id"] == expected


# AI 回覆缺少地點欄位
def test_parse_missing_location():
    result = ai_parser.parse_reply(
        "查詢|耳機", "我在找耳機"
    )
    assert result["action"] == "查詢"
    assert result["category"] == "耳機"
    assert result["location"] == "未知"


# AI 完全沒有回覆
def test_parse_empty_reply():
    result = ai_parser.parse_reply("", "你好")
    assert result == {
        "action": "未知",
        "category": "未知",
        "location": "未知",
        "item_id": None,
    }


# 關鍵字版假 AI：確認查詢與登記的判斷
@pytest.mark.parametrize("user_text, expected", [
    ("有人撿到學生證嗎", "查詢"),
    ("我在操場撿到一個水壺", "登記"),
])
def test_keyword_ask_action(user_text, expected):
    ask = ai_parser.make_keyword_ask()
    result = ai_parser.parse_message(user_text, ask)
    assert result["action"] == expected