"""生成模型准确率评测数据（B2B 线索 + 专家分数）"""
from __future__ import annotations

import csv
import json
import random
import sys
from pathlib import Path
from typing import Dict, List, Any

from faker import Faker
from openai import OpenAI


CURRENT_DIR = Path(__file__).resolve()
BACKEND_DIR = CURRENT_DIR.parents[2]
REPO_ROOT = CURRENT_DIR.parents[3]
OUTPUT_PATH = BACKEND_DIR / "evals" / "datasets" / "scoring_ground_truth.csv"

sys.path.insert(0, str(BACKEND_DIR))

from app_config import settings  # noqa: E402


INDUSTRIES = [
    "SaaS",
    "制造业",
    "金融科技",
    "医疗健康",
    "教育培训",
    "物流供应链",
    "新能源",
    "零售电商",
    "企业服务",
    "工业自动化",
    "建筑工程",
]

FALLBACK_BEHAVIORS = [
    "访问官网首页",
    "浏览产品页",
    "查看价格方案",
    "下载白皮书",
    "填写试用表单",
    "观看产品演示视频",
    "订阅产品资讯",
    "在线咨询客服",
    "搜索集成方案",
    "查看成功案例",
]


def generate_base_leads(count: int, faker: Faker) -> List[Dict[str, Any]]:
    leads: List[Dict[str, Any]] = []
    for idx in range(1, count + 1):
        rand = random.random()
        if rand < 0.2:
            registered_capital = random.randint(100_000, 499_000)
        elif rand < 0.6:
            registered_capital = random.randint(500_000, 10_000_000)
        else:
            registered_capital = random.randint(10_000_001, 50_000_000)

        leads.append(
            {
                "lead_id": idx,
                "company_name": faker.company(),
                "industry": random.choice(INDUSTRIES),
                "registered_capital": registered_capital,
                "has_website_behavior": random.random() < 0.65,
            }
        )
    return leads


def build_behavior_prompt(leads: List[Dict[str, Any]]) -> str:
    payload = [
        {
            "id": lead["lead_id"],
            "company_name": lead["company_name"],
            "industry": lead["industry"],
            "has_website_behavior": lead["has_website_behavior"],
        }
        for lead in leads
    ]
    return (
        "你是B2B线索分析专家，请根据输入的公司信息生成网站行为。\n"
        "输出要求：返回JSON数组，每个元素包含 id 和 website_behavior 字段。\n"
        "website_behavior 是字符串数组；如果 has_website_behavior 为 false，数组必须为空。\n"
        "不要输出任何多余文本，只输出JSON。\n"
        f"输入数据：{json.dumps(payload, ensure_ascii=False)}"
    )


def parse_json_response(text: str) -> Any:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start = text.find("[")
        end = text.rfind("]")
        if start != -1 and end != -1 and end > start:
            return json.loads(text[start : end + 1])
    raise ValueError("无法解析模型返回的JSON")


def generate_behaviors_with_openai(leads: List[Dict[str, Any]]) -> Dict[int, List[str]]:
    client = OpenAI(
        api_key=settings.DEEPSEEK_API_KEY,
        base_url=settings.DEEPSEEK_BASE_URL,
    )
    prompt = build_behavior_prompt(leads)
    response = client.chat.completions.create(
        model=settings.DEEPSEEK_MODEL,
        temperature=0.6,
        messages=[
            {"role": "system", "content": "你只输出JSON，不要任何解释。"},
            {"role": "user", "content": prompt},
        ],
    )
    content = response.choices[0].message.content or ""
    data = parse_json_response(content)
    behavior_map: Dict[int, List[str]] = {}
    if isinstance(data, list):
        for item in data:
            if not isinstance(item, dict):
                continue
            lead_id = item.get("id")
            behaviors = item.get("website_behavior", [])
            if isinstance(lead_id, int) and isinstance(behaviors, list):
                behavior_map[lead_id] = [str(b) for b in behaviors]
    return behavior_map


def fallback_behaviors(has_behavior: bool) -> List[str]:
    if not has_behavior:
        return []
    size = random.randint(2, 4)
    return random.sample(FALLBACK_BEHAVIORS, size)


def compute_ground_truth_score(registered_capital: int, has_behavior: bool) -> int:
    if registered_capital > 10_000_000 and has_behavior:
        return random.randint(80, 95)
    if registered_capital < 500_000:
        return random.randint(20, 40)
    return random.randint(50, 70)


def main() -> None:
    faker = Faker("zh_CN")
    leads = generate_base_leads(50, faker)

    behavior_map: Dict[int, List[str]] = {}
    try:
        behavior_map = generate_behaviors_with_openai(leads)
    except Exception as exc:
        raise RuntimeError(
            "调用 OpenAI (DeepSeek) 生成网站行为失败，请检查 DEEPSEEK_API_KEY/Base URL 配置。"
        ) from exc

    rows: List[Dict[str, Any]] = []
    for lead in leads:
        behaviors = behavior_map.get(
            lead["lead_id"], fallback_behaviors(lead["has_website_behavior"])
        )
        score = compute_ground_truth_score(
            lead["registered_capital"], lead["has_website_behavior"]
        )
        rows.append(
            {
                "lead_id": lead["lead_id"],
                "company_name": lead["company_name"],
                "industry": lead["industry"],
                "registered_capital": lead["registered_capital"],
                "has_website_behavior": lead["has_website_behavior"],
                "website_behavior": json.dumps(behaviors, ensure_ascii=False),
                "ground_truth_score": score,
            }
        )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_PATH.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(f"生成完成：{OUTPUT_PATH}")


if __name__ == "__main__":
    main()
