from datetime import datetime, timedelta
from app.database import SessionLocal, init_db
from app.models.company import Company
from app.models.data_source import DataSource
from app.models.keyword import Keyword
from app.models.opportunity import Opportunity
from app.models.setting import Setting

COMPANIES = [
    ("宝武钢铁集团", "钢铁"),
    ("河钢集团有限公司", "钢铁"),
    ("青山控股集团有限公司", "钢铁"),
    ("敬业集团有限公司", "钢铁"),
    ("江苏沙钢集团有限公司", "钢铁"),
    ("首钢集团有限公司", "钢铁"),
    ("万华化学集团股份有限公司", "化工"),
    ("恒力石化股份有限公司", "化工"),
    ("桐昆集团股份有限公司", "化工"),
    ("江西铜业集团有限公司", "有色金属"),
    ("铜陵有色金属集团控股有限公司", "有色金属"),
    ("中国铝业集团有限公司", "有色金属"),
    ("安徽海螺集团有限责任公司", "水泥"),
    ("中国建材集团有限公司", "水泥"),
    ("玖龙纸业（控股）有限公司", "造纸"),
    ("理文造纸有限公司", "造纸"),
]

GREEN_KEYWORDS = ["绿电直连", "储能项目", "节能改造", "碳中和"]
PROJECT_KEYWORDS = ["EPC总承包", "招标公告", "中标公示", "战略合作协议"]

OPPORTUNITIES_DATA = [
    ("宝武钢铁集团", "绿电直连", "招标公告", ["绿电", "光伏", "储能"],
     "发布2026年度绿电直连项目招标公告，计划在湛江钢铁基地建设200MW光伏发电及配套储能系统，预计投资规模3.5亿元，寻找EPC总承包商。", "high"),
    ("万华化学集团股份有限公司", "节能改造", "战略布局", ["节能", "碳中和", "技改"],
     "宣布'双碳'战略路线图，计划未来3年投资20亿元实施全厂节能改造项目，包括工艺优化、余热利用、智慧能源管理等，首批项目预计Q2启动。", "high"),
    ("安徽海螺集团", "储能项目", "中标公示", ["储能", "锂电池", "调峰"],
     "芜湖海螺水泥厂10MW/20MWh储能电站项目中标结果公示，中标人为某新能源科技有限公司，项目用于削峰填谷及应急备用电源。", "medium"),
    ("江西铜业集团", "战略合作", "协议签署", ["绿电", "长期协议", "清洁能源"],
     "与国家电投签署绿色电力中长期协议，计划未来5年采购绿电50亿千瓦时，用于德兴铜矿等生产基地，同步推进源网荷储一体化示范项目建设。", "high"),
    ("江苏沙钢集团", "绿电直连", "项目启动", ["绿电直连", "风电", "专线"],
     "启动淮钢特钢绿电直连试点项目，拟建设风电专用线路接入厂区，预计年供电量2.8亿千瓦时，降低用电成本15%以上。", "medium"),
    ("河钢集团", "氢能利用", "技术招标", ["氢能", "炼钢", "零碳"],
     "发布氢冶金示范工程技术招标公告，寻求氢能制备、储运及高炉喷氢技术改造方案，打造全球首个全流程氢能冶金示范工厂。", "high"),
    ("桐昆集团", "光伏建设", "EPC招标", ["分布式光伏", "屋顶", "自发自用"],
     "嘉兴基地分布式光伏发电项目EPC总承包招标，利用厂房屋顶建设50MW分布式光伏，采用自发自用余电上网模式。", "medium"),
    ("中国铝业集团", "储能项目", "可行性研究", ["储能", "调频", "辅助服务"],
     "广西分公司发布大型储能电站可行性研究报告编制服务采购公告，规划容量100MW/200MWh，用于电力辅助服务市场。", "low"),
]


def seed():
    init_db()
    db = SessionLocal()
    try:
        if db.query(Company).first():
            return
        for name, industry in COMPANIES:
            db.add(Company(name=name, industry=industry, status="active"))
        db.commit()

        if db.query(Keyword).first():
            db.close()
            return
        for w in GREEN_KEYWORDS:
            db.add(Keyword(word=w, category="green"))
        for w in PROJECT_KEYWORDS:
            db.add(Keyword(word=w, category="project"))
        db.commit()

        companies_by_name = {c.name: c.id for c in db.query(Company).all()}
        base_time = datetime.utcnow() - timedelta(days=2)
        for i, (cname, type_, stage, kws, summary, priority) in enumerate(OPPORTUNITIES_DATA):
            cid = companies_by_name.get(cname)
            if not cid:
                continue
            # Spread across last 2 days and today so dashboard and reports have data
            pub = base_time + timedelta(hours=i * 4)
            db.add(Opportunity(
                company_id=cid,
                published_at=pub,
                type_=type_,
                stage=stage,
                keywords_matched=kws,
                summary=summary,
                url="#",
                priority=priority,
            ))
        # Add 1–2 opportunities with "today" (server local) so dashboard shows today_new
        now = datetime.now()
        for cname, type_, stage, kws, summary, priority in OPPORTUNITIES_DATA[:2]:
            cid = companies_by_name.get(cname)
            if cid:
                db.add(Opportunity(
                    company_id=cid,
                    published_at=now,
                    type_=type_,
                    stage=stage,
                    keywords_matched=kws,
                    summary=summary,
                    url="#",
                    priority=priority,
                ))
        db.commit()

        if not db.query(Setting).filter(Setting.key == "email").first():
            db.add(Setting(key="email", value="marketing@jfgroup.com"))
            db.add(Setting(key="daily_email_enabled", value="true"))
            db.add(Setting(key="high_priority_only", value="false"))
            db.add(Setting(key="frequency", value="daily"))
            db.commit()

        # 示例数据源（仅当表中无数据时插入，与其它 seed 逻辑一致：有 Company 则后面不 return）
        if not db.query(DataSource).first():
            companies = db.query(Company).limit(2).all()
            cid = companies[0].id if companies else None
            db.add(DataSource(
                company_id=cid,
                source_type="company_website",
                name="示例企业官网",
                url="https://example.com/news",
                crawl_interval_minutes=1440,
                enabled=True,
            ))
            db.add(DataSource(
                company_id=None,
                source_type="rss",
                name="示例RSS订阅",
                url="https://example.com/feed.xml",
                crawl_interval_minutes=360,
                enabled=True,
            ))
            db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    seed()
