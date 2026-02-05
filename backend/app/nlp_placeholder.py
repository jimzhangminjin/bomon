"""
占位 NLP：根据监控关键词在正文中做简单匹配，抽取商机线索。
后续可替换为真实 NLP/模型（如实体识别、分类、摘要等）。
"""
import logging
from typing import Optional

logger = logging.getLogger(__name__)

# 日志中正文截断长度，避免刷屏
LOG_TEXT_SNIPPET_LEN = 300


def extract_opportunities(
    text: str,
    source_url: Optional[str] = None,
    company_id: Optional[int] = None,
    keywords_green: Optional[list[str]] = None,
    keywords_project: Optional[list[str]] = None,
) -> list[dict]:
    """
    从一段文本中抽取可能的商机（占位实现：关键词匹配）。
    :param text: 正文
    :param source_url: 来源 URL，写入商机 url 字段
    :param company_id: 关联企业 ID（数据源绑定企业时传入）
    :param keywords_green: 绿色转型相关关键词
    :param keywords_project: 项目类型相关关键词
    :return: list of {type, stage, summary, url, keywords_matched, priority}，需调用方补 company_id、published_at
    """
    keywords_green = keywords_green or []
    keywords_project = keywords_project or []
    text_len = len(text or "")
    text_snippet = (text or "").strip()[:LOG_TEXT_SNIPPET_LEN]
    if text_len > LOG_TEXT_SNIPPET_LEN:
        text_snippet += "…"

    logger.info(
        "[NLP] 输入: company_id=%s, source_url=%s, 正文长度=%s, 绿色关键词=%s, 项目关键词=%s",
        company_id,
        source_url,
        text_len,
        keywords_green,
        keywords_project,
    )
    logger.debug("[NLP] 正文片段: %s", text_snippet)

    if not text or not text.strip():
        logger.info("[NLP] 结果: 正文为空，产出 0 条商机")
        return []

    text_lower = text.lower()
    found_green = [k for k in keywords_green if k and k in text_lower]
    found_project = [k for k in keywords_project if k and k in text_lower]

    logger.info(
        "[NLP] 匹配: 命中绿色=%s, 命中项目=%s",
        found_green,
        found_project,
    )

    # 至少匹配到绿色或项目类关键词才产出一条占位商机
    if not found_green and not found_project:
        logger.info("[NLP] 结果: 无关键词命中，产出 0 条商机")
        return []

    summary = (text.strip()[:500] + "…") if len(text.strip()) > 500 else text.strip()
    type_ = found_green[0] if found_green else "绿色转型"
    stage = found_project[0] if found_project else "资讯"
    keywords_matched = list(dict.fromkeys(found_green + found_project))
    priority = "high" if (found_green and found_project) else "medium"

    result = [
        {
            "type": type_,
            "stage": stage,
            "summary": summary,
            "url": source_url,
            "keywords_matched": keywords_matched,
            "priority": priority,
        }
    ]
    logger.info(
        "[NLP] 结果: 产出 1 条商机, type=%s, stage=%s, priority=%s, keywords_matched=%s",
        type_,
        stage,
        priority,
        keywords_matched,
    )
    return result
