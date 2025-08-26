
import requests
import os
import csv

# 발급받은 API 키 입력
API_KEY = "AIzaSyAOaXRS6x9iqr53ZiEMoGZiw0VarjQ_-zM"
# 검색할 키워드
SEARCH_QUERY = "교육"

# 저장 폴더 생성
thumbnail_dir = os.path.abspath("thumbnails")
os.makedirs(thumbnail_dir, exist_ok=True)

# 1 영상 검색 (search.list)
search_url = "https://www.googleapis.com/youtube/v3/search"
search_params = {
    "part": "snippet",
    "q": SEARCH_QUERY,
    "type": "video",
    "maxResults": 500,
    "key": API_KEY
}

search_response = requests.get(search_url, params=search_params).json()

# 2 영상 ID 추출
video_ids = [item["id"]["videoId"] for item in search_response.get("items", [])]

if not video_ids:
    print("검색 결과가 없습니다. API 키 또는 검색어를 확인하세요.")
else:
    # 3 영상 세부 정보 (videos.list)
    video_url = "https://www.googleapis.com/youtube/v3/videos"
    video_params = {
        "part": "snippet,statistics",
        "id": ",".join(video_ids),
        "key": API_KEY
    }

    video_response = requests.get(video_url, params=video_params).json()

    # 4 CSV 파일 저장 준비
    with open("video_info.csv", "w", newline="", encoding="utf-8-sig") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["영상ID", "제목", "채널명", "업로드날짜", "조회수", "썸네일URL", "썸네일 저장위치"])

        # 5 데이터 수집 및 저장
        for item in video_response.get("items", []):
            video_id = item["id"]
            title = item["snippet"]["title"]
            channel = item["snippet"]["channelTitle"]
            published_at = item["snippet"]["publishedAt"]
            views = item["statistics"].get("viewCount", "N/A")

            # 썸네일 URL (고해상도 우선)
            thumbnails = item["snippet"]["thumbnails"]
            thumbnail_url = thumbnails.get("maxres", thumbnails.get("high"))["url"]

            # 썸네일 저장 경로
            save_path = os.path.join(thumbnail_dir, f"{video_id}.jpg")

            # 썸네일 저장
            img_data = requests.get(thumbnail_url).content
            with open(save_path, "wb") as f:
                f.write(img_data)

            # 정보 출력
            print(f"""
            ▶ 영상 제목: {title}
            ▶ 채널명: {channel}
            ▶ 업로드 날짜: {published_at}
            ▶ 조회수: {views}
            ▶ 썸네일 URL: {thumbnail_url}
            ▶ 썸네일 저장위치: file:///{save_path.replace(os.sep, '/')}
            """)

            # CSV 파일에 저장
            writer.writerow([video_id, title, channel, published_at, views, thumbnail_url, save_path])

