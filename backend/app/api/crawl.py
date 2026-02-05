"""
手动触发一次「按数据源拉取 + NLP」任务（用于测试或立即刷新）。
"""
from fastapi import APIRouter
from app.crawler import crawl_all_sources

router = APIRouter(prefix="/crawl", tags=["crawl"])


@router.get("/trigger")
def trigger_crawl():
    """
    立即执行一次全量拉取：获取待抓取数据源 -> 拉取 -> NLP 占位抽取 -> 写入商机。
    返回本次抓取的数据源数量与新增商机数量。
    """
    result = crawl_all_sources()
    return result
