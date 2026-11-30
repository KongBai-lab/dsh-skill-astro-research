# 文献检索与追踪（arXiv / SIMBAD / ADS / Semantic Scholar）

分工：**本文件负责"找和追"**（检索、定位、论文↔数据关联）；文献真实性、DOI、公式、引文准确性核查走 `literature-verify`。

## 1. arXiv（免费、无需 token，首选）

```bash
.venv/bin/pip install -i https://pypi.tuna.tsinghua.edu.cn/simple arxiv
```

```python
import arxiv
client = arxiv.Client()          # 自动限速约 3 req/s，不要自己 sleep
s = arxiv.Search(
    query='cat:astro-ph.GA AND all:"open cluster"',
    max_results=30,
    sort_by=arxiv.SortCriterion.SubmittedDate,
)
for r in client.results(s):
    print(r.published.date(), r.title, '|', r.entry_id)
    # r.summary 摘要；r.pdf_url 全文；r.authors 作者
```

- 语法：`all:`/`ti:`/`au:`/`abs:`、`cat:astro-ph.GA`、`AND/OR/ANDNOT`、引号短语；
- 全文免费，可直接用 `r.pdf_url` 下载（别批量爬，限速内即可）。

## 2. SIMBAD（论文 ↔ 天体）

```python
from astroquery.simbad import Simbad
tab = Simbad.query_bibcode('2018A&A...618A..93C')   # 这篇论文涉及的天体
Simbad.query_objectids('M 67')                       # 天体全部别名（便于检索）
```

- SIMBAD 的 bibcode 检索是"论文 → 天体"方向；"天文体 → 论文"用 VizieR 目录或 ADS 更直接。

## 3. ADS（可选，需免费 token）

**免费**：ADS 由 NASA 资助、SAO 运营，个人使用免费；注册账号后生成 API token 也免费。
**全文**：ADS 只索引，全文是否可下取决于出版商/机构订阅；arXiv 版免费。
**与 SciX 的关系**：2026-11-16 起 ADS 已并入 SciX（Science Explorer，scixplorer.org），用同一套 ADS 账号登录，库/通知/设置自动转移；**ADS API 与 token 不变**，两站通用。

获取 token：登录 <https://ui.adsabs.harvard.edu> → 用户设置 → API Token → Generate a new key。

```bash
export ADS_API_TOKEN='xxxxxxxx'
.venv/bin/pip install -i https://pypi.tuna.tsinghua.edu.cn/simple ads
```

```python
import ads
ads.config.token = '替换为你的 token'
papers = ads.SearchQuery(q='open cluster M67', fl=['bibcode','title','year','citation_count'], rows=25)
for p in papers:
    print(p.bibcode, p.year, p.title, p.citation_count)
```

引用追踪（谁引用了某文）：

```python
papers = ads.SearchQuery(q='citations(bibcode:2018A&A...618A..93C)',
                         fl=['bibcode','title','year'], rows=100)
```

**配额与合规（重点）**：
- 官方 Rate Limit Policy：**5000 次普通请求/天**（按 endpoint 限速，UTC 午夜重置）；响应头 `X-RateLimit-Limit/Remaining/Reset` 是准绳；
- 需要更高额度：邮件 `adshelp@cfa.harvard.edu`，说明用途、当前用量、脚本片段、期望额度和时长；
- **禁止**系统性批量下载/爬取、复制 ADS 核心体验、把数据再分发；长期存 API 返回数据要先联系 ADS；
- 违反会被封账号。

## 4. Semantic Scholar（无 token 的引用追踪替代）

```python
import requests
r = requests.get('https://api.semanticscholar.org/graph/v1/paper/DOI:<doi>/citations',
                 params={'fields': 'title,year,authors,externalIds', 'limit': 100}, timeout=30)
for c in r.json().get('data', []):
    print(c['citingPaper']['year'], c['citingPaper']['title'])
```

- 免费但限速（无 token 约 100 req / 5 min），别循环猛打；
- DOI 或 `ARXIV:<id>` 都能当 paper id。

## 4b. OpenAlex（免费学术索引，WoS/Scopus 的开放替代）

```python
import requests
params = {'search': 'open cluster M67', 'per-page': 25,
          'filter': 'publication_year:>2015', 'mailto': 'you@nao.cas.cn'}
d = requests.get('https://api.openalex.org/works', params=params, timeout=30).json()
print(d['meta']['count'])
for w in d['results']:
    print(w['publication_year'], w['cited_by_count'], w['title'], w['doi'])
```

- 免费、无 token；`mailto` 进礼貌池，别循环猛打（约 10 req/s）；
- 适合查引用数、作者/机构产出、跨学科检索——WoS/Scopus 的免费替代；
- 每个 work 的 `cited_by_api_url` 可直接查引文；`filter=` 支持年份、作者、机构、主题。

## 4c. Crossref（DOI 元数据，核对期刊/卷/页）

```python
import requests
# 按题名查 DOI 及卷页
r = requests.get('https://api.crossref.org/works',
                 params={'query': 'A Gaia DR2 view of the open cluster population',
                         'rows': 3, 'mailto': 'you@nao.cas.cn'}, timeout=30)
for i in r.json()['message']['items']:
    print(i['DOI'], i['title'][0], i.get('container-title'), i.get('volume'), i.get('page'))

# 用 DOI 取单条元数据
m = requests.get('https://api.crossref.org/works/10.1051/0004-6361/201832843',
                 timeout=30).json()['message']
print(m['title'][0], m.get('container-title'), m.get('volume'), m.get('page'))
```

- 免费、无 token；配合 `literature-verify` 核对 DOI 与卷页；
- 限速：礼貌池，正常串行查询即可。

> 分工：**OpenAlex** 查引用/作者/跨学科；**Crossref** 核 DOI 与卷页；WoS/Scopus 只在有机构订阅时手动用，不写流程。

## 5. 论文 ↔ 星表（VizieR 关联）

- VizieR 目录号与 bibcode 一一对应：`J/A+A/618/A93` ↔ `2018A&A...618A..93C`（规则：`J/<刊>/<卷>/<首字母>` + 年 + 刊 + 卷 + 首字母）；
- 拿到 bibcode 后：`Vizier.get_catalogs('J/A+A/618/A93')` 取表；反向用 `Vizier.find_catalogs` 或目录页的 bibcode 字段；
- 输出进 dossier 时保留 bibcode 与表键，便于复查。

## 6. 合规提醒（写进交付文档）

- arXiv 预印本免费；出版商 PDF 只在有订阅时下；
- 不把 ADS 返回内容批量存库或转给第三方；
- 引用注明来源：`This research has made use of the NASA Astrophysics Data System Bibliographic Services.`
