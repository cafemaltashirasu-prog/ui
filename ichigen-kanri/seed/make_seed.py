"""倉庫の在庫明細（lots.tsv）から、一元管理のデータベースに入れる初期データを作る。

使い方:  python make_seed.py   → docs/ に1件1ファイルのJSONを書き出します。
lots.tsv の列: ロット番号, 入庫日(YYMMDD), 荷姿, 品名, 規格, 1ケースkg, 賞味期限, 入庫ケース, 残ケース
"""
import json
import re
from pathlib import Path

B = Path(__file__).resolve().parent
CATS = [("しらす・ちりめん", "しらす|シラス|ちりめん"), ("からすみ", "からすみ|カラスミ|ボラ子"), ("メヒカリ", "メヒカリ|めひかり|目光"),
        ("カレイ・ヒラメ", "カレイ|ヒラメ"), ("ホッケ", "ホッケ|ほっけ"), ("鮭・鱈", "鮭|鱈|タラ"), ("ブリ", "ブリ|ぶり"),
        ("赤貝・ほや・いか", "赤貝|ほや|いか|イカ|タコ")]
SUPPLIERS = ["宮城県漁業協同組合 仙南支所(閖上)", "宮城県漁業協同組合 仙南支所(亘理)", "相馬双葉漁業協同組合", "マル浜水産", "タツミ産業"]


def cat(name):
    return next((c for c, r in CATS if re.search(r, name)), "その他")


def main():
    docs, names = {}, []
    src = B / "lots.tsv"
    lines = src.read_text(encoding="utf-8").splitlines() if src.exists() else []
    for line in lines:
        lot, d, pack, item, spec, kgpc, best, inc, cs = line.split("\t")
        kind = "原料" if "原料" in item or "ボラ子" in item or item == "刺網ほっけ" else "製品"
        docs["lots/L" + lot] = {"id": "L" + lot, "lotNo": lot, "item": item, "spec": spec, "pack": pack, "kgpc": float(kgpc),
                                "inDate": f"20{d[:2]}-{d[2:4]}-{d[4:]}", "inCases": float(inc), "cases": float(cs),
                                "kg": round(float(cs) * float(kgpc), 3), "best": best, "wh": "W02", "kind": kind,
                                "src": "倉庫在庫明細から取込"}
        if item not in names:
            names.append(item)
    for i, n in enumerate(names):
        docs[f"items/i{i:03d}"] = {"id": f"i{i:03d}", "name": n, "cat": cat(n), "cost": "", "price": ""}
    for i, n in enumerate(SUPPLIERS):
        docs[f"partners/p{i:02d}"] = {"id": f"p{i:02d}", "name": n, "kind": "仕入先", "close": 31, "month": 1, "day": 31,
                                      "note": "条件は仮（末締め翌月末）。請求書で確認して直す"}
    docs["cfg/main"] = {"id": "main", "cash": "", "cashDate": "", "stockAsOf": "2026年12月4日"}
    out = B / "docs"
    out.mkdir(exist_ok=True)
    for k, v in docs.items():
        (out / (k.replace("/", "__") + ".json")).write_text(json.dumps(v, ensure_ascii=False), encoding="utf-8")
    print(len(docs), "件を", out, "に書き出しました")


if __name__ == "__main__":
    main()
