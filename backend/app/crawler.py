"""
按数据源拉取 + 占位 NLP：从 data_sources 拉取内容，调用 NLP 占位抽取商机并写入 opportunities。
支持三种抓取方式互为备份：1) 直接 HTTP 2) Playwright 渲染 3) 同源 RSS。
"""
import logging
import re
from datetime import datetime, timezone, timedelta
from urllib.parse import urljoin, urlparse

import requests
import feedparser
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.data_source import DataSource
from app.models.opportunity import Opportunity
from app.models.company import Company
from app.models.keyword import Keyword
from app.models.setting import Setting
from app.mailer import send_email
from app.nlp_placeholder import extract_opportunities

logger = logging.getLogger(__name__)
REQUEST_TIMEOUT = 15
PLAYWRIGHT_TIMEOUT_MS = 20000
MAX_BODY_LEN = 50000
LOG_SNIPPET_LEN = 250
# 用于匹配的正文在日志中展示长度（便于核对为何无关键词命中）
LOG_STRIPPED_TEXT_LEN = 1200
# 正文低于此长度时启用 Playwright / RSS 备份
SPA_THRESHOLD = 500

# 部分站点对无 User-Agent 或爬虫请求返回 403，使用常见浏览器头降低被拒概率
DEFAULT_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}


def _get_sources_to_crawl(db: Session) -> list[DataSource]:
    """取已启用且到达抓取间隔的数据源。"""
    now = datetime.now(timezone.utc)
    rows = db.query(DataSource).filter(DataSource.enabled.is_(True)).all()
    out = []
    for r in rows:
        if r.last_crawled_at is None:
            out.append(r)
            continue
        next_at = r.last_crawled_at + timedelta(minutes=r.crawl_interval_minutes)
        # 统一按 UTC 比较（MySQL 返回的可能是 naive）
        next_naive = next_at.replace(tzinfo=None) if next_at.tzinfo else next_at
        now_naive = now.replace(tzinfo=None) if now.tzinfo else now
        if now_naive >= next_naive:
            out.append(r)
    logger.info("[爬虫] 待抓取数据源数量=%s, ids=%s", len(out), [s.id for s in out])
    return out


def _strip_html(html: str) -> str:
    """去掉 HTML 标签，保留可见文本，便于占位 NLP 关键词匹配。"""
    if not html:
        return ""
    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:MAX_BODY_LEN]


def _fetch_page(url: str) -> str:
    """拉取 URL 正文（占位：整页文本，不做解析）。若站点未声明 charset，强制按 UTF-8 解码避免中文乱码。"""
    try:
        resp = requests.get(url, timeout=REQUEST_TIMEOUT, headers=DEFAULT_HEADERS)
        resp.raise_for_status()
        if resp.encoding is None or resp.encoding.upper() in ("ISO-8859-1", "ASCII"):
            resp.encoding = "utf-8"
        text = (resp.text or "")[:MAX_BODY_LEN]
        snippet = text[:LOG_SNIPPET_LEN] + ("…" if len(text) > LOG_SNIPPET_LEN else "")
        logger.info("[爬虫] fetch_page url=%s, 原始内容长度=%s, 片段=%s", url, len(text), snippet)
        return text
    except Exception as e:
        logger.warning("fetch_page %s: %s", url, e)
        return ""


def _fetch_rss(url: str) -> list[tuple[str, str, str]]:
    """拉取 RSS，返回 [(title, link, summary_or_content), ...]。"""
    try:
        parsed = feedparser.parse(url, agent=DEFAULT_HEADERS["User-Agent"])
        out = []
        for e in getattr(parsed, "entries", [])[:50]:
            title = getattr(e, "title", "") or ""
            link = getattr(e, "link", "") or ""
            summary = getattr(e, "summary", "") or getattr(e, "description", "") or ""
            content = getattr(e, "content", [{}])
            if isinstance(content, list) and content:
                body = content[0].get("value", "") or summary
            else:
                body = summary
            text = f"{title}\n{body}".strip()
            if text:
                out.append((title, link, text))
        logger.info("[爬虫] fetch_rss url=%s, 条目数=%s, 首条标题=%s", url, len(out), out[0][0][:80] if out else "")
        return out
    except Exception as e:
        logger.warning("fetch_rss %s: %s", url, e)
        return []


def _fetch_page_playwright(url: str) -> str:
    """
    使用 Playwright 无头浏览器渲染页面后取正文（用于 JS 渲染的 SPA）。
    若未安装 Playwright 或启动失败，返回空字符串。
    """
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        logger.debug("[爬虫] Playwright 未安装，跳过无头浏览器抓取")
        return ""

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=["--no-sandbox", "--disable-setuid-sandbox"])
            try:
                page = browser.new_page()
                page.goto(url, wait_until="networkidle", timeout=PLAYWRIGHT_TIMEOUT_MS)
                page.wait_for_timeout(2000)
                body = page.query_selector("body")
                text = (body.inner_text() if body else "")[:MAX_BODY_LEN]
                logger.info("[爬虫] fetch_page_playwright url=%s, 渲染后正文长度=%s", url, len(text))
                return text
            finally:
                browser.close()
    except Exception as e:
        logger.warning("[爬虫] fetch_page_playwright %s: %s", url, e)
        return ""


def _extract_rss_links_from_html(html: str, page_url: str) -> list[str]:
    """
    从首屏 HTML 中解析 <link rel="alternate" type="application/rss+xml" href="..."> 等，
    返回绝对 URL 列表（去重）。
    """
    if not html:
        return []
    # 匹配 <link ... type="application/rss+xml" 或 atom+xml ... href="...">
    # 属性顺序可能不同，用两个方向：type 在前 href 在后，或 href 在前 type 在后
    rss_type = r'application/(?:rss|atom)\+xml'
    found = set()
    # type=... href=...
    for m in re.finditer(
        rf'<link\s[^>]*?type\s*=\s*["\']?{rss_type}["\']?[^>]*?href\s*=\s*["\']([^"\']+)["\']',
        html, re.IGNORECASE
    ):
        found.add(urljoin(page_url, (m.group(1) or "").strip()))
    # href=... type=...
    for m in re.finditer(
        rf'<link\s[^>]*?href\s*=\s*["\']([^"\']+)["\'][^>]*?type\s*=\s*["\']?{rss_type}["\']?',
        html, re.IGNORECASE
    ):
        found.add(urljoin(page_url, (m.group(1) or "").strip()))
    if found:
        logger.info("[爬虫] 从页面解析到 RSS/Atom 链接: %s", list(found))
    return list(found)


def _try_rss_from_html(html: str, page_url: str) -> list[tuple[str, str, str]]:
    """
    从页面 HTML 中解析出 RSS/Atom 链接并拉取，返回 [(title, link, text), ...]。
    若当前页无链接，再抓取同源首页解析（不少站点只在首页放 feed 链接）。
    若无链接或均无条目则返回 []。
    """
    urls = _extract_rss_links_from_html(html, page_url)
    if not urls:
        parsed = urlparse(page_url)
        origin = f"{parsed.scheme}://{parsed.netloc}"
        if origin.rstrip("/") != page_url.rstrip("/"):
            homepage = origin + "/" if not origin.endswith("/") else origin
            raw_home = _fetch_page(homepage)
            urls = _extract_rss_links_from_html(raw_home, homepage)
    if not urls:
        return []
    for rss_url in urls:
        items = _fetch_rss(rss_url)
        if items:
            logger.info("[爬虫] 从页面解析的 RSS 成功 url=%s 条目数=%s", rss_url, len(items))
            return items
    logger.info("[爬虫] 从页面解析的 RSS 链接均无可用条目，尝试过的 url=%s", urls)
    return []


def _try_rss_for_origin(page_url: str) -> list[tuple[str, str, str]]:
    """
    根据页面 URL 推导同源 RSS 地址并拉取，作为备份。
    尝试常见路径：feed.xml, rss, feed, rss.xml, atom.xml, index.xml 等。
    返回 [(title, link, text), ...]，若均无内容则返回 []。
    """
    parsed = urlparse(page_url)
    origin = f"{parsed.scheme}://{parsed.netloc}"
    candidates = [
        urljoin(origin + "/", "feed.xml"),
        urljoin(origin + "/", "rss"),
        urljoin(origin + "/", "feed"),
        urljoin(origin + "/", "rss.xml"),
        urljoin(origin + "/", "atom.xml"),
        urljoin(origin + "/", "index.xml"),
        urljoin(origin + "/", "atom"),
    ]
    for rss_url in candidates:
        items = _fetch_rss(rss_url)
        if items:
            logger.info("[爬虫] 同源 RSS 备份成功 url=%s 条目数=%s", rss_url, len(items))
            return items
    logger.info("[爬虫] 同源 RSS 备份未发现可用 feed，尝试过的路径=%s", candidates)
    return []


def _crawl_one_source(db: Session, source: DataSource) -> int:
    """
    抓取一个数据源：拉取内容 -> NLP 占位抽取 -> 写入 opportunities，更新 last_crawled_at。
    返回本源本次写入的商机数量。
    """
    url = (source.url or "").strip()
    if not url:
        logger.warning("[爬虫] 数据源 id=%s name=%s 无 URL，跳过", source.id, source.name)
        return 0

    # 行业通用源（company_id 为空）：为所有 active 企业各写一条商机；否则仅写绑定企业
    company_ids = []
    if source.company_id is not None:
        company_ids = [source.company_id]
    else:
        company_ids = [c.id for c in db.query(Company).filter(Company.status == "active").all()]
    if not company_ids:
        logger.warning("[爬虫] 数据源 id=%s 无可用企业，跳过", source.id)
        return 0

    keywords_green = [r.word for r in db.query(Keyword).filter(Keyword.category == "green").all()]
    keywords_project = [r.word for r in db.query(Keyword).filter(Keyword.category == "project").all()]
    logger.info(
        "[爬虫] 开始抓取 source_id=%s name=%s type=%s url=%s company_ids=%s, 绿色关键词数=%s 项目关键词数=%s",
        source.id,
        source.name,
        source.source_type,
        url,
        company_ids,
        len(keywords_green),
        len(keywords_project),
    )

    now = datetime.now(timezone.utc)
    count = 0

    if source.source_type == "rss":
        items = _fetch_rss(url)
        logger.info("[爬虫] RSS 抓取到 %s 条，逐条做 NLP 匹配", len(items))
        for idx, (title, link, text) in enumerate(items):
            logger.info("[爬虫] RSS 条目 %s/%s title=%s 正文长度=%s", idx + 1, len(items), title[:60], len(text))
            for opp in extract_opportunities(
                text,
                source_url=link or url,
                company_id=company_ids[0],
                keywords_green=keywords_green,
                keywords_project=keywords_project,
            ):
                for cid in company_ids:
                    db.add(
                        Opportunity(
                            company_id=cid,
                            published_at=now,
                            type_=opp["type"],
                            stage=opp["stage"],
                            keywords_matched=opp["keywords_matched"],
                            summary=opp["summary"],
                            url=opp.get("url"),
                            priority=opp.get("priority", "medium"),
                        )
                    )
                    count += 1
                logger.info("[爬虫] 写入商机 type=%s stage=%s priority=%s 企业数=%s", opp["type"], opp["stage"], opp.get("priority"), len(company_ids))
    else:
        rss_items = []
        # 方案 1：直接 HTTP 抓取
        raw = _fetch_page(url)
        text = _strip_html(raw)
        logger.info("[爬虫] 网页抓取(HTTP) strip_html 后长度=%s", len(text))
        # 正文过短时启用备份：Playwright 渲染 -> 同源 RSS
        if len(text) < SPA_THRESHOLD:
            logger.info("[爬虫] 正文较短，启用备份: Playwright -> 页面内 RSS 链接 -> 同源猜路径")
            text_pw = _fetch_page_playwright(url)
            if text_pw and len(text_pw) > len(text):
                text = text_pw[:MAX_BODY_LEN]
                logger.info("[爬虫] 使用 Playwright 渲染结果，长度=%s", len(text))
            if len(text) < SPA_THRESHOLD:
                rss_items = _try_rss_from_html(raw, url) or _try_rss_for_origin(url)
                if rss_items:
                    for title, link, item_text in rss_items:
                        for opp in extract_opportunities(
                            item_text,
                            source_url=link or url,
                            company_id=company_ids[0],
                            keywords_green=keywords_green,
                            keywords_project=keywords_project,
                        ):
                            for cid in company_ids:
                                db.add(
                                    Opportunity(
                                        company_id=cid,
                                        published_at=now,
                                        type_=opp["type"],
                                        stage=opp["stage"],
                                        keywords_matched=opp["keywords_matched"],
                                        summary=opp["summary"],
                                        url=opp.get("url"),
                                        priority=opp.get("priority", "medium"),
                                    )
                                )
                                count += 1
                            logger.info("[爬虫] 写入商机(RSS备份) type=%s stage=%s 企业数=%s", opp["type"], opp["stage"], len(company_ids))
                    text = ""
        # 完整展示用于匹配的正文（截断到 LOG_STRIPPED_TEXT_LEN），便于核对
        if text:
            snippet = text[:LOG_STRIPPED_TEXT_LEN] + ("…(以下省略，共%s字)" % len(text) if len(text) > LOG_STRIPPED_TEXT_LEN else "")
            logger.info("[爬虫] 用于 NLP 匹配的正文内容: %s", snippet)
        if len(text) < SPA_THRESHOLD and not rss_items:
            logger.info("[爬虫] 提示: 正文仍较短且无同源 RSS，可手动配置该站 RSS 或确保 Playwright 已安装。")
        # 单页正文做 NLP（未走 RSS 备份时）
        if text:
            for opp in extract_opportunities(
                text,
                source_url=url,
                company_id=company_ids[0],
                keywords_green=keywords_green,
                keywords_project=keywords_project,
            ):
                for cid in company_ids:
                    db.add(
                        Opportunity(
                            company_id=cid,
                            published_at=now,
                            type_=opp["type"],
                            stage=opp["stage"],
                            keywords_matched=opp["keywords_matched"],
                            summary=opp["summary"],
                            url=opp.get("url"),
                            priority=opp.get("priority", "medium"),
                        )
                    )
                    count += 1
                logger.info("[爬虫] 写入商机 type=%s stage=%s priority=%s 企业数=%s", opp["type"], opp["stage"], opp.get("priority"), len(company_ids))

    source.last_crawled_at = now
    db.commit()
    logger.info("[爬虫] 数据源 id=%s 完成，本次产出商机数=%s", source.id, count)
    return count


def crawl_all_sources() -> dict:
    """
    定时任务入口：获取待抓取数据源，逐个拉取 + NLP + 落库。
    返回 {"sources_crawled": int, "opportunities_created": int, "error": str | None}
    """
    logger.info("[爬虫] crawl_all_sources 开始")
    db = SessionLocal()
    notify_sent = False
    try:
        sources = _get_sources_to_crawl(db)
        if not sources:
            logger.info("[爬虫] 无待抓取数据源，结束")
            return {"sources_crawled": 0, "opportunities_created": 0, "error": None}
        total_created = 0
        for s in sources:
            try:
                n = _crawl_one_source(db, s)
                total_created += n
            except Exception as e:
                logger.exception("crawl_one_source id=%s: %s", s.id, e)
        try:
            notify_sent = _maybe_notify_new_opportunities(db)
        except Exception as e:
            logger.exception("notify email failed: %s", e)
        logger.info("[爬虫] crawl_all_sources 结束 sources_crawled=%s opportunities_created=%s notify_sent=%s", len(sources), total_created, notify_sent)
        return {"sources_crawled": len(sources), "opportunities_created": total_created, "error": None}
    except Exception as e:
        logger.exception("crawl_all_sources: %s", e)
        return {"sources_crawled": 0, "opportunities_created": 0, "error": str(e)}
    finally:
        db.close()


def _get_setting(db: Session, key: str, default: str | None = None) -> str | None:
    s = db.query(Setting).filter(Setting.key == key).first()
    return s.value if s else default


def _set_setting(db: Session, key: str, value: str) -> None:
    s = db.query(Setting).filter(Setting.key == key).first()
    if s:
        s.value = value
    else:
        s = Setting(key=key, value=value)
        db.add(s)
    db.commit()


def _maybe_notify_new_opportunities(db: Session) -> bool:
    """
    发送邮件通知（实时模式）：
    - 开关：daily_email_enabled == true
    - 收件人：settings.email
    - 频率：settings.frequency == "realtime" 时，每次抓取后推送最近一次未推送的商机
    - high_priority_only == true 时仅推送高优先级
    - 记录 last_email_sent_at，避免重复推送
    """
    enabled = (_get_setting(db, "daily_email_enabled") or "false").lower() == "true"
    if not enabled:
        return False
    frequency = (_get_setting(db, "frequency") or "daily").lower()
    if frequency != "realtime":
        return False
    recipient = _get_setting(db, "email")
    if not recipient:
        logger.warning("[通知] 未配置收件人 email，跳过推送")
        return False
    high_only = (_get_setting(db, "high_priority_only") or "false").lower() == "true"
    last_sent_raw = _get_setting(db, "last_email_sent_at")
    now = datetime.utcnow()
    try:
        last_sent = datetime.fromisoformat(last_sent_raw) if last_sent_raw else None
    except Exception:
        last_sent = None
    since = last_sent or (now - timedelta(minutes=60))
    qs = (
        db.query(Opportunity, Company)
        .join(Company, Opportunity.company_id == Company.id)
        .filter(Opportunity.published_at >= since, Opportunity.published_at <= now)
        .order_by(Opportunity.published_at.desc())
    )
    if high_only:
        qs = qs.filter(Opportunity.priority == "high")
    rows = qs.all()
    if not rows:
        _set_setting(db, "last_email_sent_at", now.isoformat())
        logger.info("[通知] 无新商机需要推送")
        return False
    lines = []
    for opp, comp in rows:
        lines.append(
            f"[{opp.priority}] {opp.published_at.strftime('%Y-%m-%d %H:%M') if opp.published_at else ''} "
            f"{comp.name if comp else ''} {opp.type_}/{opp.stage} 关键词:{','.join(opp.keywords_matched or [])} "
            f"{(opp.summary or '')[:120]}..."
        )
        if opp.url:
            lines.append(f"链接: {opp.url}")
        lines.append("")
    subject = f"商机推送 {now.strftime('%Y-%m-%d %H:%M')} 共{len(rows)}条"
    body = "\n".join(lines)
    ok = send_email(subject, body, [recipient])
    if ok:
        _set_setting(db, "last_email_sent_at", now.isoformat())
    return ok
