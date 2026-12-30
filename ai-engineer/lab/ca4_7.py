# Purpose: solution to the exercise: a robots.txt reader and a polite timetable: who may be fetched at all, and no site gets more than one visit per pause, however many pages of it are wanted.
import heapq, urllib.robotparser as R
ROBOTS = {"news.example": "User-agent: *\nDisallow: /abo/\nCrawl-delay: 2\n\nUser-agent: SomeAIBot\nDisallow: /\n", "blog.example": "", "shop.example": "User-agent: *\nDisallow: /\n"}
def allowed(url, bot="KaveriSearch"): host, path = url.split("/", 1); p = R.RobotFileParser(); p.parse(ROBOTS[host].splitlines()); return p.can_fetch(bot, "/" + path), float(p.crawl_delay(bot) or 1)
def plan(urls, workers=4):          # list of (second, url): at most `workers` at once, per site one per pause
    free, out, q = {}, [], [(0., i, u) for i, u in enumerate(urls)]; heapq.heapify(q); busy = [0.] * workers; heapq.heapify(busy)
    while q:
        t, i, u = heapq.heappop(q); ok, gap = allowed(u); host = u.split("/")[0]
        if not ok: out.append((None, u)); continue
        t = max(t, busy[0], free.get(host, 0.)); heapq.heapreplace(busy, t + .5); free[host] = t + gap; out.append((t, u))
    return out
if __name__ == "__main__":
    U = ["news.example/a", "news.example/b", "news.example/abo/x", "news.example/c", "blog.example/1", "blog.example/2", "shop.example/kettle"]; P = plan(U); [print(f"{'not allowed' if t is None else f'second {t:.1f}':12} {u}") for t, u in P]
    news = [t for t, u in P if t is not None and u.startswith("news")]; assert all(b - a >= 2 for a, b in zip(news, news[1:])) and allowed("news.example/a", "SomeAIBot")[0] is False and sum(t is None for t, _ in P) == 2
