"""Nghiên cứu mở rộng: chuyển dữ liệu JSON danh mục chi tiêu sang dạng tuple (tên, list) bằng đệ quy."""
import json

from danh_muc import category_report

JULY_JSON = """
{
    "name": "Tháng 7",
    "items": [
        {
            "name": "Ăn uống",
            "items": [
                150000,
                {"name": "Trà sữa", "items": [55000, 35000, -15000]},
                95000
            ]
        },
        {
            "name": "Di chuyển",
            "items": [
                {"name": "GrabBike", "items": [30000, 45000]},
                {"name": "Gửi xe", "items": [20000]}
            ]
        },
        {
            "name": "Mua sắm",
            "items": [420000]
        },
        {
            "name": "Du lịch",
            "items": []
        }
    ]
}
"""


def json_to_category(node):
    """Chuyển đệ quy object JSON {"name": ..., "items": [...]} sang tuple (tên, list phần tử)."""
    converted_items = []
    for item in node["items"]:
        if isinstance(item, dict):
            converted_items.append(json_to_category(item))
        else:
            converted_items.append(item)
    return (node["name"], converted_items)


if __name__ == "__main__":
    raw_tree = json.loads(JULY_JSON)
    july_category = json_to_category(raw_tree)
    print(category_report(july_category))