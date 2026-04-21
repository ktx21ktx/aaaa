#!/usr/bin/env python3
"""YouTube 트렌드 브리핑 생성 스크립트"""

import os
import json
import requests
from datetime import datetime, timedelta, timezone

API_KEY = os.environ.get("YOUTUBE_API_KEY")
KEYWORDS = ["노트북LM", "notebooklm"]
MAX_RESULTS = 5
RECIPIENT = "ktx21ktx@gmail.com"


def search_youtube(keyword):
    """키워드로 최근 1개월 YouTube 영상 검색 (재시도 포함)"""
    import time
    one_month_ago = (datetime.now(timezone.utc) - timedelta(days=30)).strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    )
    url = "https://www.googleapis.com/youtube/v3/search"
    params = {
        "part": "snippet",
        "q": keyword,
        "type": "video",
        "order": "relevance",
        "publishedAfter": one_month_ago,
        "maxResults": MAX_RESULTS,
        "key": API_KEY,
    }
    for attempt, delay in enumerate([0, 2, 4, 8]):
        if delay:
            time.sleep(delay)
        try:
            resp = requests.get(url, params=params, timeout=15)
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            if attempt == 3:
                raise
            print(f"  ↩️  재시도 {attempt+1}/3 ({delay}s 후): {e}")
    return {"items": []}


def get_video_stats(video_ids):
    """영상 ID 목록으로 조회수 등 통계 조회 (재시도 포함)"""
    import time
    url = "https://www.googleapis.com/youtube/v3/videos"
    params = {
        "part": "statistics",
        "id": ",".join(video_ids),
        "key": API_KEY,
    }
    for attempt, delay in enumerate([0, 2, 4, 8]):
        if delay:
            time.sleep(delay)
        try:
            resp = requests.get(url, params=params, timeout=15)
            resp.raise_for_status()
            items = resp.json().get("items", [])
            return {item["id"]: item["statistics"] for item in items}
        except Exception as e:
            if attempt == 3:
                print(f"  ⚠️  통계 조회 실패 (조회수 0으로 처리): {e}")
                return {}
    return {}


def analyze_title_patterns(all_videos):
    """영상 제목 패턴 분석"""
    patterns = {
        "숫자 포함": 0,
        "질문형 (?)": 0,
        "비교형 (vs/대)": 0,
        "방법/가이드형": 0,
        "리뷰/후기형": 0,
    }
    for v in all_videos:
        title = v["title"]
        if any(c.isdigit() for c in title):
            patterns["숫자 포함"] += 1
        if "?" in title or "까" in title or "할까" in title:
            patterns["질문형 (?)"] += 1
        if "vs" in title.lower() or " 대 " in title or "비교" in title:
            patterns["비교형 (vs/대)"] += 1
        if any(k in title for k in ["방법", "가이드", "사용법", "tutorial", "how to", "활용"]):
            patterns["방법/가이드형"] += 1
        if any(k in title for k in ["리뷰", "후기", "review", "솔직"]):
            patterns["리뷰/후기형"] += 1
    return patterns


def build_report(results_by_keyword):
    """브리핑 보고서 생성"""
    now_str = datetime.now().strftime("%Y년 %m월 %d일 %H:%M")
    lines = []
    lines.append(f"📊 유튜브 트렌드 아침 브리핑 — {now_str}")
    lines.append("=" * 60)

    all_videos = []

    for keyword, videos in results_by_keyword.items():
        lines.append(f"\n🔍 키워드: [{keyword}]")
        lines.append("-" * 50)
        if not videos:
            lines.append("  검색 결과 없음")
            continue
        for i, v in enumerate(videos, 1):
            views = int(v.get("viewCount", 0))
            views_str = f"{views:,}"
            title_link = f'<a href="{v["url"]}">{v["title"]}</a>'
            lines.append(f"  {i}. {title_link}")
            lines.append(f"     채널: {v['channel']} | 조회수: {views_str} | 게시일: {v['published'][:10]}")
        all_videos.extend(videos)

    # 제목 패턴 분석
    lines.append("\n\n📐 제목 패턴 분석")
    lines.append("-" * 50)
    patterns = analyze_title_patterns(all_videos)
    total = len(all_videos) if all_videos else 1
    for pattern, count in sorted(patterns.items(), key=lambda x: -x[1]):
        pct = count / total * 100
        lines.append(f"  • {pattern}: {count}건 ({pct:.0f}%)")

    # 핵심 포인트 3가지
    lines.append("\n\n💡 우리 채널 참고 핵심 포인트 3가지")
    lines.append("-" * 50)

    top_pattern = max(patterns, key=patterns.get)
    key_points = []

    if patterns["방법/가이드형"] >= 2:
        key_points.append(
            "1️⃣  [실용 콘텐츠 우선] '사용법·활용 가이드' 형식이 상위 조회수를 점유합니다. "
            "노트북LM 실제 활용 시나리오를 단계별로 보여주는 튜토리얼 영상이 유효합니다."
        )
    else:
        key_points.append(
            "1️⃣  [실용 콘텐츠 우선] 검색 결과 상위 영상 중 '방법/활용' 키워드가 많이 보입니다. "
            "구체적인 사용 사례나 워크플로를 다루는 영상 기획을 고려하세요."
        )

    if patterns["숫자 포함"] >= 2:
        key_points.append(
            "2️⃣  [숫자·목록 제목 활용] 제목에 숫자를 넣은 영상이 클릭률이 높습니다. "
            "'노트북LM 5가지 활용법', 'Top 3 기능' 처럼 구체적 수치로 신뢰감을 높이세요."
        )
    else:
        key_points.append(
            "2️⃣  [명확한 혜택 전달] 제목에서 시청자가 얻는 구체적 가치를 앞에 배치하세요. "
            "예: '노트북LM으로 논문 요약 10분 만에 끝내기'"
        )

    if patterns["비교형 (vs/대)"] >= 1:
        key_points.append(
            "3️⃣  [비교·경쟁 포지셔닝] 'vs NotebookLM' 형식의 비교 영상이 트래픽을 끌고 있습니다. "
            "ChatGPT, Gemini 등 유사 도구와의 비교 리뷰로 검색 유입을 노려볼 수 있습니다."
        )
    else:
        key_points.append(
            "3️⃣  [키워드 다양화] 영문 'notebooklm'과 한글 '노트북LM' 두 키워드를 모두 제목·설명에 넣어 "
            "영문 검색 트래픽도 함께 흡수하세요."
        )

    lines.extend(key_points)

    lines.append("\n" + "=" * 60)
    lines.append("본 브리핑은 YouTube Data API v3 기준으로 자동 생성되었습니다.")

    return "\n".join(lines)


def send_email_smtp(subject, body_html, recipient):
    """Gmail SMTP(환경변수 인증)로 이메일 전송"""
    import smtplib
    from email.mime.multipart import MIMEMultipart
    from email.mime.text import MIMEText

    smtp_user = os.environ.get("GMAIL_USER") or os.environ.get("EMAIL_USER")
    smtp_pass = os.environ.get("GMAIL_APP_PASSWORD") or os.environ.get("EMAIL_PASSWORD")

    if not smtp_user or not smtp_pass:
        return False, "GMAIL_USER / GMAIL_APP_PASSWORD 환경변수가 설정되지 않았습니다."

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = smtp_user
    msg["To"] = recipient

    plain = body_html.replace("<a href=\"", "").replace("\">", " (").replace("</a>", ")")
    msg.attach(MIMEText(plain, "plain", "utf-8"))
    html_body = "<html><body><pre style='font-family:sans-serif;line-height:1.7'>" + body_html + "</pre></body></html>"
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(smtp_user, smtp_pass)
        server.sendmail(smtp_user, recipient, msg.as_bytes())
    return True, "전송 완료"


def main():
    if not API_KEY:
        print("❌ YOUTUBE_API_KEY 환경변수가 설정되지 않았습니다.")
        return

    results_by_keyword = {}

    for keyword in KEYWORDS:
        print(f"🔎 '{keyword}' 검색 중...")
        try:
            data = search_youtube(keyword)
            items = data.get("items", [])
            video_ids = [item["id"]["videoId"] for item in items if item.get("id", {}).get("videoId")]
            stats = get_video_stats(video_ids) if video_ids else {}

            videos = []
            for item in items:
                vid_id = item.get("id", {}).get("videoId")
                if not vid_id:
                    continue
                snippet = item["snippet"]
                s = stats.get(vid_id, {})
                videos.append({
                    "id": vid_id,
                    "title": snippet["title"],
                    "channel": snippet["channelTitle"],
                    "published": snippet["publishedAt"],
                    "url": f"https://www.youtube.com/watch?v={vid_id}",
                    "viewCount": s.get("viewCount", "0"),
                })
            results_by_keyword[keyword] = videos
        except Exception as e:
            print(f"  ⚠️  '{keyword}' 검색 오류: {e}")
            results_by_keyword[keyword] = []

    report = build_report(results_by_keyword)
    print("\n" + report)

    # 이메일 전송 시도
    print(f"\n📧 {RECIPIENT} 으로 메일 전송 시도 중...")
    today = datetime.now().strftime("%Y-%m-%d")
    subject = f"[유튜브 트렌드 브리핑] 노트북LM / NotebookLM — {today}"
    ok, msg = send_email_smtp(subject, report, RECIPIENT)
    if ok:
        print(f"✅ 메일 전송 성공: {msg}")
    else:
        print(f"⚠️  메일 전송 실패: {msg}")
        print("   → 아래 브리핑 내용을 직접 복사하여 사용하세요.")


if __name__ == "__main__":
    main()
