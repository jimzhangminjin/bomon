"""
定时任务：按间隔执行「按数据源拉取 + NLP 占位」任务。
"""
import logging
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

from app.crawler import crawl_all_sources

logger = logging.getLogger(__name__)

# 默认每 15 分钟跑一次；可改为环境变量 CRAWL_INTERVAL_MINUTES
CRAWL_INTERVAL_MINUTES = 15
_scheduler: BackgroundScheduler | None = None


def _crawl_job():
    """调度器回调：执行一次全量拉取。"""
    try:
        result = crawl_all_sources()
        logger.info(
            "crawl_job done: sources_crawled=%s opportunities_created=%s error=%s",
            result["sources_crawled"],
            result["opportunities_created"],
            result.get("error"),
        )
    except Exception as e:
        logger.exception("crawl_job: %s", e)


def start_scheduler(interval_minutes: int = CRAWL_INTERVAL_MINUTES) -> None:
    """启动后台调度器，按 interval_minutes 执行拉取任务。"""
    global _scheduler
    if _scheduler is not None:
        return
    _scheduler = BackgroundScheduler()
    _scheduler.add_job(
        _crawl_job,
        trigger=IntervalTrigger(minutes=interval_minutes),
        id="crawl_all_sources",
        replace_existing=True,
    )
    _scheduler.start()
    logger.info("scheduler started, crawl every %s minutes", interval_minutes)


def stop_scheduler() -> None:
    """停止调度器。"""
    global _scheduler
    if _scheduler is None:
        return
    _scheduler.shutdown(wait=False)
    _scheduler = None
    logger.info("scheduler stopped")
