# -*- coding: utf-8 -*-
"""경매도우미 지도(정적 GitHub Pages)용 경량 낙찰 표본 데이터 생성.

원본: mini-apps/auction-helper-proto/peer_samples_data.py (v2 열 형식, lzma+base85)
  - 유효 낙찰 표본 7,539건(2026-07~12, 서울·경기·인천)
  - 출력: web-apps/auction-helper-map/data/peer_rates.json
    * 개인정보 0건 — 좌표(5자리) · 용도계열 · 감정가(만원) · 낙찰가(만원) · 낙찰가율(%)
    * columns: la(위도) ln(경도) c(용도계열 0 아파트·1 다세대·연립·2 단독·다가구·4 대지)
               r(낙찰가율 %) a(감정가 만원) s(낙찰가 만원)
    * 약 280KB (브라우저에서 1·3·5km 반경·용도별 분포를 즉시 계산)
"""
import base64
import json
import lzma
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                       # web-apps/auction-helper-map
PROTO = os.path.join(os.path.dirname(os.path.dirname(ROOT)), "mini-apps", "auction-helper-proto")
OUT = os.path.join(ROOT, "data", "peer_rates.json")


def main():
    sys.path.insert(0, PROTO)
    from peer_samples_data import SOLD_PACKED  # type: ignore

    doc = json.loads(lzma.decompress(base64.b85decode(SOLD_PACKED)).decode("utf-8"))
    cols = doc["cols"]
    n = len(cols["la"])
    la = [round(float(v), 5) for v in cols["la"]]
    ln = [round(float(v), 5) for v in cols["ln"]]
    c = [int(v) for v in cols["c"]]
    a = [round(int(v) / 10000) for v in cols["a"]]          # 만원
    s = [round(int(v) / 10000) for v in cols["s"]]          # 만원
    r = [round(int(sv) / int(av) * 100.0, 1) for av, sv in zip(cols["a"], cols["s"])]

    meta = doc.get("meta") or {}
    out = {
        "v": 1,
        "meta": {
            "used": meta.get("used", n),
            "months": meta.get("months", ["2026-07", "2026-12"]),
            "source": meta.get("source", "대법원 경매정보·경매마당 낙찰결과 아카이브"),
            "today": meta.get("today", "2026-12-24"),
            "unit": "la,ln=위경도(5자리) · c=용도계열(0 아파트, 1 다세대·연립, 2 단독·다가구, 4 대지) · r=낙찰가율(%) · a=감정가(만원) · s=낙찰가(만원)",
            "note": "낙찰가율 = 낙찰가 ÷ 감정가 × 100. 개인 식별 정보 없음.",
        },
        "n": n,
        "la": la,
        "ln": ln,
        "c": c,
        "r": r,
        "a": a,
        "s": s,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    text = json.dumps(out, ensure_ascii=False, separators=(",", ":"))
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text)
    print("wrote", OUT, len(text.encode("utf-8")), "bytes, n =", n)


if __name__ == "__main__":
    main()
