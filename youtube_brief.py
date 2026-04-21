#!/usr/bin/env python3
"""YouTube 트렌드 브리핑 스크립트"""

import os
import json
import urllib.request
import urllib.parse
from datetime import datetime, timedelta, timezone

API_KEY = os.environ.get("YOUTUBE_API_KEY", "")
KEYWORDS = ["노트북LM", "notelm"]
MAX_RESULTS = 5

def youtube_search(keyword: str) -> list[dict]:
    one_month_ago = (datetime.now(timezone.utc) - timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
    params = {
        "part": "snippet",
        "q": keyword,
        "type": "video",
        "order": "relevance",
        "maxResults": MAX_RESULTS,
        "publishedAfter": one_month_ago,
        "key": API_KEY,
    }
    url = "https://www.googleapis.com/youtube/v3/search?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=10) as resp:
        data = json.loads(resp.read())
    return data.get("items", [])

def get_video_stats(video_ids: list[str]) -> dict:
    params = {
        "part": "statistics",
        "id": ",".join(video_ids),
        "key": API_KEY,
    }
    url = "https://www.googleapis.com/youtube/v3/videos?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=10) as resp:
        data = json.loads(resp.read())
    return {item["id"]: item["statistics"] for item in data.get("items", [])}

def analyze_title_patterns(titles: list[str]) -> list[str]:
    patterns = []
    num_count = sum(1 for t in titles if any(c.isdigit() for c in t))
    q_count = sum(1 for t in titles if "?" in t or "？" in t or t.endswith("가") or "방법" in t or "하는법" in t)
    cmp_count = sum(1 for t in titles if "vs" in t.lower() or "비교" in t or "차이" in t or "대" in t)
    how_count = sum(1 for t in titles if "하는 방법" in t or "사용법" in t or "튜토리얼" in t or "tutorial" in t.lower() or "how" in t.lower())
    review_count = sum(1 for t in titles if "리뷰" in t or "review" in t.lower() or "후기" in t)

    total = len(titles)
    if num_count: patterns.append(f"숫자 포함형: {num_count}/{total}개 ({num_count*100//total}%)")
    if q_count: patterns.append(f"질문·방법 제시형: {q_count}/{total}개 ({q_count*100//total}%)")
    if cmp_count: patterns.append(f"비교형: {cmp_count}/{total}개 ({cmp_count*100//total}%)")
    if how_count: patterns.append(f"튜토리얼·How-to형: {how_count}/{total}개 ({how_count*100//total}%)")
    if review_count: patterns.append(f"리뷰·후기형: {review_count}/{total}개 ({review_count*100//total}%)")
    if not patterns:
        patterns.append("명확한 패턴 없음 (정보성 나열형 다수)")
    return patterns

def fmt_views(v: str) -> str:
    n = int(v)
    if n >= 10000:
        return f"{n//10000}만{(n%10000)//1000}천"
    if n >= 1000:
        return f"{n//1000}천"
    return str(n)

def build_report(results: dict) -> str:
    today = datetime.now().strftime("%Y년 %m월 %d일")
    lines = [
        f"=" * 60,
        f"  유튜브 트렌드 브리핑 — {today}",
        f"  키워드: {', '.join(KEYWORDS)}",
        f"=" * 60,
        "",
    ]

    all_titles = []
    for keyword, videos in results.items():
        lines.append(f"▶ 키워드: [{keyword}]")
        lines.append(f"  최근 1개월 내 관련성 상위 {len(videos)}개 영상")
        lines.append("")
        for i, v in enumerate(videos, 1):
            title = v["title"]
            channel = v["channel"]
            views = v.get("views", "N/A")
            views_str = fmt_views(views) if views != "N/A" else "N/A"
            lines.append(f"  {i}. {title}")
            lines.append(f"     채널: {channel}  |  조회수: {views_str}")
            all_titles.append(title)
        lines.append("")

    # 제목 패턴 분석
    lines.append("─" * 60)
    lines.append("📊 제목 패턴 분석 (전체 키워드 통합)")
    lines.append("")
    patterns = analyze_title_patterns(all_titles)
    for p in patterns:
        lines.append(f"  • {p}")
    lines.append("")

    # 채널 핵심 포인트
    lines.append("─" * 60)
    lines.append("💡 우리 채널 참고 핵심 포인트 3가지")
    lines.append("")

    # 동적으로 포인트 도출
    pattern_strs = " ".join(patterns)
    points = []

    if "튜토리얼" in pattern_strs or "How-to" in pattern_strs:
        points.append(
            "1. [실용성 우선] '어떻게 쓰는가'에 집중하세요\n"
            "   튜토리얼·How-to 패턴이 높은 비율을 차지합니다.\n"
            "   실제 사용 시나리오와 단계별 가이드를 제공하면\n"
            "   검색 유입과 시청 완료율이 동시에 상승합니다."
        )
    if "숫자" in pattern_strs:
        points.append(
            "2. [제목에 숫자 삽입] 클릭률을 높이는 숫자 활용\n"
            "   '5가지 활용법', 'TOP 3 기능' 등 숫자를 포함하면\n"
            "   썸네일과 제목에서 시선을 빠르게 잡을 수 있습니다."
        )
    if "비교" in pattern_strs:
        points.append(
            "3. [비교·포지셔닝] 경쟁 도구와 비교 콘텐츠 제작\n"
            "   '노트북LM vs ChatGPT' 등 비교형 제목은 구매·선택\n"
            "   단계의 시청자를 집중 공략하며 댓글 참여도도 높습니다."
        )

    # 포인트가 3개 미만이면 기본 포인트 보충
    defaults = [
        "1. [빠른 업로드] 신규 기능 출시 48시간 내 영상 공개\n"
        "   최근 1개월 내 업로드 영상이 상위 노출되는 경향이 강합니다.\n"
        "   기능 업데이트 발표 즉시 숏폼 또는 리뷰 영상을 제작하세요.",
        "2. [검색 최적화] 한글+영문 키워드 혼용 전략\n"
        "   '노트북LM'과 'NotebookLM' 둘 다 제목/설명에 포함하면\n"
        "   한국어·영어 검색 쿼리를 동시에 커버할 수 있습니다.",
        "3. [롱테일 주제] 세부 활용 사례로 경쟁 낮추기\n"
        "   일반적인 소개보다 '논문 정리', '업무 자동화' 등\n"
        "   특정 사용 사례에 집중하면 경쟁 채널이 적어집니다.",
    ]
    idx = 0
    while len(points) < 3 and idx < len(defaults):
        if defaults[idx] not in points:
            points.append(defaults[idx])
        idx += 1

    for p in points[:3]:
        lines.append(f"  {p}")
        lines.append("")

    lines.append("=" * 60)
    lines.append(f"  생성일시: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("=" * 60)
    return "\n".join(lines)

def main():
    if not API_KEY:
        print("오류: YOUTUBE_API_KEY 환경변수가 설정되지 않았습니다.")
        return

    results = {}
    for keyword in KEYWORDS:
        print(f"[{keyword}] 검색 중...")
        items = youtube_search(keyword)
        video_ids = [item["id"]["videoId"] for item in items if item.get("id", {}).get("videoId")]
        stats = get_video_stats(video_ids) if video_ids else {}
        videos = []
        for item in items:
            vid_id = item.get("id", {}).get("videoId")
            if not vid_id:
                continue
            snippet = item.get("snippet", {})
            view_count = stats.get(vid_id, {}).get("viewCount", "N/A")
            videos.append({
                "title": snippet.get("title", ""),
                "channel": snippet.get("channelTitle", ""),
                "published": snippet.get("publishedAt", "")[:10],
                "video_id": vid_id,
                "views": view_count,
            })
        results[keyword] = videos

    report = build_report(results)
    print(report)

    # 결과 파일 저장
    out_path = "/home/user/aaaa/youtube_brief_result.txt"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(report)
    print(f"\n[저장됨] {out_path}")

    return report

if __name__ == "__main__":
    main()
