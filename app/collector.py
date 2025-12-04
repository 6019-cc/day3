import urllib.parse
import requests
from bs4 import BeautifulSoup


def collect_baidu_news(keyword: str, timeout: int = 10):
    q = urllib.parse.quote(keyword)
    url = (
        "https://www.baidu.com/s?rtt=1&bsst=1&cl=2&tn=news&rsv_dl=ns_pc&word=" + q
    )
    headers = {
        "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
        "accept-language": "zh-CN,zh;q=0.9,en;q=0.8",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "cache-control": "no-cache",
        "upgrade-insecure-requests": "1",
    }
    resp = requests.get(url, headers=headers, timeout=timeout)
    resp.raise_for_status()
    html = resp.text
    soup = BeautifulSoup(html, "html.parser")
    items = []
    blocks = soup.select("div.result") or soup.select("div.c-container") or soup.select("article")
    for b in blocks:
        a = b.select_one("h3 a") or b.select_one("a")
        if not a:
            continue
        title = a.get_text(strip=True)
        link = a.get("href") or ""
        summary = ""
        s = (
            b.select_one(".c-abstract")
            or b.select_one(".news-summary")
            or b.select_one(".summary")
        )
        if s:
            summary = s.get_text(" ", strip=True)
        else:
            p = b.find("p")
            summary = p.get_text(" ", strip=True) if p else ""
        source = ""
        src = (
            b.select_one(".c-author")
            or b.select_one(".source")
            or b.select_one(".news-source")
        )
        if src:
            source = src.get_text(" ", strip=True)
        img = b.select_one("img")
        cover = img.get("src") if img and img.has_attr("src") else ""
        items.append(
            {
                "title": title,
                "summary": summary,
                "cover": cover,
                "url": link,
                "source": source,
            }
        )
    return items

