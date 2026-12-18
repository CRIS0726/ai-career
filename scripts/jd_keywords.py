"""JD 关键词频次统计

读取 JD 收集表（CSV），统计高频技能词，按出现条数排序输出，并写入报告文件。

用法：
    python scripts\\jd_keywords.py                 # 读 data/jd_data.csv
    python scripts\\jd_keywords.py 某个文件.csv     # 读指定文件
    python scripts\\jd_keywords.py --top 15         # 只看前 15 个
"""

import argparse
import csv
import io
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_INPUT = ROOT / "data" / "jd_data.csv"
DEFAULT_OUTPUT = ROOT / "data" / "jd_keyword_report.csv"

# 规范技能词 -> 在 JD 文本里可能的写法（英文不区分大小写）
# 想统计别的词，直接往这里加一行即可，例如 "Go": ["go", "golang"]
SKILLS = {
    "Python": ["python"],
    "PyTorch": ["pytorch", "torch"],
    "TensorFlow": ["tensorflow"],
    "LLM/大模型": ["大模型", "llm", "大语言模型"],
    "Transformer": ["transformer"],
    "RAG 检索增强": ["rag", "检索增强"],
    "LangChain/LlamaIndex": ["langchain", "llamaindex", "llama index"],
    "Agent 智能体": ["agent", "智能体"],
    "Prompt 工程": ["prompt", "提示词"],
    "微调/LoRA": ["微调", "finetune", "fine-tune", "lora", "sft"],
    "向量数据库": ["向量数据库", "向量检索", "milvus", "faiss", "chroma", "pinecone"],
    "数据处理": ["pandas", "numpy", "数据清洗", "数据分析"],
    "机器学习基础": ["机器学习", "深度学习", "machine learning", "deep learning"],
    "NLP": ["nlp", "自然语言处理"],
    "后端接口": ["fastapi", "flask", "django", "后端", "接口开发"],
    "Docker": ["docker", "容器"],
    "Kubernetes": ["kubernetes", "k8s"],
    "Linux": ["linux", "shell", "命令行"],
    "数据库/SQL": ["sql", "mysql", "postgres", "postgresql"],
    "部署/推理优化": ["vllm", "tensorrt", "量化", "推理优化", "模型部署", "部署"],
    "Git": ["git", "github"],
    "数学/算法基础": ["数学", "概率", "线性代数", "算法基础"],
    "英文文献": ["英文", "论文", "文献"],
}


ENCODINGS = ("utf-8-sig", "utf-8", "gb18030")  # gb18030 是 GBK 的超集，放最后兜底
REQUIRED_COLUMNS = ("公司", "岗位名称", "硬性要求", "加分项")


def read_text(path):
    """按顺序尝试多种编码读取，返回 (文本, 实际使用的编码)。"""
    raw = path.read_bytes()
    for enc in ENCODINGS:
        try:
            return raw.decode(enc), enc
        except UnicodeDecodeError:
            continue
    # 全部失败时用替换字符兜底，保证不崩
    return raw.decode("gb18030", errors="replace"), "gb18030(含无法识别字符)"


def guess_delimiter(text):
    try:
        return csv.Sniffer().sniff(text[:4096], delimiters=",;\t|").delimiter
    except csv.Error:
        return ","


def load_rows(path):
    """读取 CSV，返回 (行字典列表, 编码, 问题列表)。

    兼容 utf-8-sig / utf-8 / gb18030；字段内换行由 csv 模块处理；
    列数不齐的行会补齐或截断，并记录为问题而不是崩溃。
    """
    text, encoding = read_text(path)
    if not text.strip():
        return [], encoding, []

    reader = csv.reader(io.StringIO(text), delimiter=guess_delimiter(text))
    header = None
    rows = []
    problems = []
    for row in reader:
        if not any((c or "").strip() for c in row):
            continue  # 跳过空行
        if header is None:
            header = [(c or "").strip().lstrip("\ufeff") for c in row]
            continue
        if len(row) != len(header):
            problems.append(
                f"第 {reader.line_num} 行有 {len(row)} 个字段，表头是 {len(header)} 个"
                "（常见原因：字段内含英文逗号但没加引号），已按表头补齐/截断"
            )
            row = (row + [""] * len(header))[: len(header)]
        rows.append(dict(zip(header, row)))

    if header is None:
        problems.append("文件里没有任何内容行")
    return rows, encoding, problems


def field(row, name):
    return (row.get(name) or "").strip()


def count_skills(rows):
    """返回 (硬性要求计数, 加分项计数, 涉及 JD 计数)。同一份 JD 里同一个词只算一次。"""
    hard = Counter()
    plus = Counter()
    hit = Counter()
    for row in rows:
        hard_text = field(row, "硬性要求")
        plus_text = field(row, "加分项")
        for skill, aliases in SKILLS.items():
            in_hard = any(re.search(re.escape(a), hard_text, re.IGNORECASE) for a in aliases)
            in_plus = any(re.search(re.escape(a), plus_text, re.IGNORECASE) for a in aliases)
            if in_hard:
                hard[skill] += 1
            if in_plus:
                plus[skill] += 1
            if in_hard or in_plus:
                hit[skill] += 1
    return hard, plus, hit


def build_table(rows):
    hard, plus, hit = count_skills(rows)
    total = len(rows)
    table = []
    for skill in SKILLS:
        if hit[skill] == 0:
            continue
        table.append(
            {
                "关键词": skill,
                "硬性要求条数": hard[skill],
                "加分项条数": plus[skill],
                "涉及JD数": hit[skill],
                "占比": f"{hit[skill] / total * 100:.0f}%" if total else "0%",
            }
        )
    table.sort(key=lambda r: (-r["涉及JD数"], -r["硬性要求条数"], r["关键词"]))
    return table, total


def default_report_path(input_path):
    """按输入文件名生成报告名，避免副线数据覆盖主表报告。

    jd_data.csv     -> jd_keyword_report.csv
    jd_data_d.csv   -> jd_keyword_report_d.csv
    jd_template.csv -> jd_keyword_report_template.csv
    """
    stem = input_path.stem
    if stem == "jd_data":
        return DEFAULT_OUTPUT
    if stem.startswith("jd_data"):
        tag = stem[len("jd_data"):]
    elif stem.startswith("jd_"):
        tag = stem[len("jd_"):]
    else:
        tag = stem
    tag = re.sub(r"[^0-9A-Za-z\u4e00-\u9fa5]+", "_", tag).strip("_") or "report"
    return DEFAULT_OUTPUT.with_name(f"jd_keyword_report_{tag}.csv")


def print_table(table, total, top, source_name):
    print(f"共读取 {total} 条 JD（来源：{source_name}）")
    if total == 0:
        print(f"表里还没有数据，先往 {source_name} 里填 JD。")
        return
    print()
    header = f"{'关键词':<22}{'硬性':>6}{'加分':>6}{'涉及JD':>8}{'占比':>8}"
    print(header)
    print("-" * len(header))
    for row in table[:top]:
        print(
            f"{row['关键词']:<22}{row['硬性要求条数']:>6}{row['加分项条数']:>6}"
            f"{row['涉及JD数']:>8}{row['占比']:>8}"
        )
    print("-" * len(header))
    print(f"共统计到 {len(table)} 个技能词，展示前 {min(top, len(table))} 个。")
    print("说明：一条 JD 里同一个词只算一次，占比 = 涉及 JD 数 / 总条数。")


def write_report(table, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=["关键词", "硬性要求条数", "加分项条数", "涉及JD数", "占比"]
        )
        writer.writeheader()
        writer.writerows(table)


def main():
    parser = argparse.ArgumentParser(description="统计 JD 中的高频技能词")
    parser.add_argument(
        "input",
        nargs="?",
        default=str(DEFAULT_INPUT),
        help="JD 表路径，默认 data/jd_data.csv；副线可用 data/jd_data_d.csv",
    )
    parser.add_argument("--top", type=int, default=20, help="展示前 N 个关键词")
    parser.add_argument(
        "--out",
        default=None,
        help="报告输出路径，默认按输入文件名生成（主表为 data/jd_keyword_report.csv）",
    )
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.is_absolute():
        input_path = Path.cwd() / input_path
    if not input_path.exists():
        print(f"找不到文件：{input_path}")
        return 1

    rows, encoding, problems = load_rows(input_path)
    table, total = build_table(rows)
    try:
        source_name = str(input_path.relative_to(Path.cwd()))
    except ValueError:
        source_name = str(input_path)
    print_table(table, total, args.top, source_name)
    print(f"识别编码：{encoding}")
    if rows:
        missing = [c for c in REQUIRED_COLUMNS if c not in rows[0]]
        if missing:
            print(f"⚠ 表头缺少字段：{'、'.join(missing)}，这些字段会被当成空值")
    for problem in problems:
        print(f"⚠ {problem}")

    if total:
        out_path = Path(args.out) if args.out else default_report_path(input_path)
        if not out_path.is_absolute():
            out_path = Path.cwd() / out_path
        write_report(table, out_path)
        print(f"\n报告已写入：{out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
