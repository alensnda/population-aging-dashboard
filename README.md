# 全国人口老龄化时空演变与养老压力分析 · Web 大屏

数据可视化课程大作业。以**官方公开统计数据**为基础，构建「数据采集（ETL）→ MySQL → Spring Boot 接口 → Vue + ECharts 大屏」的完整链路。

- **数据范围**：全国 + 31 省级行政区；普查断面 2000 / 2010 / 2020 + 全国年度序列 2008—2025
- **大屏形态**：深色科技蓝，设计画布 1920×2160（双屏滚动），`transform: scale()` 等比缩放
- **数据原则**：全部来自官方公开渠道，逐条标注来源 URL 与口径，报告可核验；不造假、不插值补齐

---

## 一、技术栈

| 层 | 技术 |
|---|---|
| ETL | Python 3（pandas / BeautifulSoup）离线清洗，输出 CSV → 生成 SQL |
| 数据库 | MySQL 8.0（库名 `aging_dashboard`，utf8mb4） |
| 后端 | Spring Boot 3.2.5 · Java 17 · MyBatis-Plus 3.5.5 · Knife4j 4.5.0 · Hutool |
| 前端 | Vue 3.4 · Vite 5 · ECharts 5.5 · echarts-gl 2.0.9 · axios |

## 二、目录结构

```
population-aging-dashboard/
├── README.md                       本文件
├── docs/
│   ├── 数据来源说明.md              逐条数据来源 URL + 口径 + 校验（交付溯源依据）
│   ├── 数据库设计.md                8 张表结构、粒度、口径说明
│   ├── 参考项目技术总结.md          P0 参考项目调研
│   └── 答辩预案与风险说明.md        可能被提问的问题 + 标准回答
├── etl/                            Python 离线 ETL
│   ├── 01..05_*.py                 采集 / 清洗 / 校验 / 五普解析
│   ├── common.py
│   ├── raw/                        原始数据（保留，不修改）
│   └── output/                     清洗后 CSV + validation_report.txt
├── db/
│   ├── schema.sql                  建库建表（先执行）
│   ├── data.sql                    数据导入（后执行，自动生成）
│   └── gen_data_sql.py             CSV → data.sql 生成器
├── backend/                        Spring Boot 后端
└── frontend/                       Vue3 大屏前端
```

> `frontend-backup-v1/` 为改造前的整版备份（不含 `node_modules`），不属于交付运行内容。

## 三、运行步骤

### 1. 准备数据库（顺序不可颠倒）

```bash
# ① 建库建表
mysql -u root -p --default-character-set=utf8mb4 < db/schema.sql
# ② 导入数据（data.sql 由 etl/output/*.csv 生成）
mysql -u root -p --default-character-set=utf8mb4 < db/data.sql
```

> **编码必须是 UTF-8 / utf8mb4**，否则中文乱码。
> 预期行数：8 张表合计 **9,477 行**（`dim_region` 31 / `dim_age_group` 22 / `fact_population_age` 8,832 / `fact_aging_indicator` 111 / `fact_elderly_care` 310 / `fact_aging_pressure` 31 / `fact_urban_rural_aging` 131 / `fact_pension_lifeexp` 9）。

### 2. 启动后端

口令不写入代码，通过环境变量注入。

**IDEA**：Run/Debug Configurations → Environment variables 增加 `DB_PASSWORD=<你的 MySQL 口令>`（用户名默认 `root`，可用 `DB_USER` 覆盖）。

**命令行**：

```bash
# Windows PowerShell
$env:JAVA_HOME="D:\Java"
$env:DB_PASSWORD="<你的 MySQL 口令>"
& "<maven>\bin\mvn.cmd" -f backend/pom.xml spring-boot:run
```

- 服务地址 `http://localhost:8080/api`
- 接口文档（Knife4j）`http://localhost:8080/api/doc.html`

### 3. 启动前端

```bash
cd frontend
npm install
npm run dev
```

开发服务器默认 `5173`，`/api` 已代理到 `http://localhost:8080`（见 `frontend/vite.config.js`）。

## 四、后端接口（8 个）

| 方法 | 路径 | 用途 |
|---|---|---|
| GET | `/api/dashboard/overview` | 顶部 KPI（最新年份全国 60+ 人口/占比、65+ 占比、老年抚养比、每千名老人机构床位数） |
| GET | `/api/aging/trend` | 全国年度趋势（2008—2025） |
| GET | `/api/aging/rank?year=&order=&limit=` | 分省老龄化率排行 |
| GET | `/api/aging/pyramid?region=&year=` | 人口金字塔（2010 六普，分年龄×性别） |
| GET | `/api/aging/map?year=` | 分省地图数据（2010/2020） |
| GET | `/api/aging/supply-demand?year=` | 养老供需散点（老龄化率 × 每千名老人床位数） |
| GET | `/api/aging/urban-rural` | 城乡老龄化对比（2010 分省 + 2020 全国） |
| GET | `/api/aging/pressure-rank?year=&limit=` | 养老压力指数榜（熵权-TOPSIS） |

统一响应结构：`Result<T> = { code, message, data }`。

## 五、关键口径与已知限制（详见 `docs/数据来源说明.md`）

- **老龄化率** = 60 岁及以上人口 / 总人口。
- **老年抚养比（2020 分省）** 由七普官方年龄比重算术推导（65+ / 15-64），已用 2010 官方值反算验证 31/31 吻合。
- **养老压力指数** 为本项目自建指标，主口径为**熵权-TOPSIS 客观赋权综合评价**（老龄化率+ / 老年抚养比+ / 每千名老人床位数−），另附乘除、等权两套稳健性对照。
- **每千名老人床位数** 口径为「注册登记养老机构床位数 / 60+ 人口」，不含社区养老床位，故低于民政部公开口径。
- **数据缺口**：分省养老床位季报缺 2019Q4—2020Q3；2020 年分省无绝对人口数、无城乡明细、无单岁金字塔（官方源为图片，不解析）。缺口均断点留空，未插值补齐。

## 六、交付打包说明

交付压缩包**只含源码、数据脚本与文档**，不含构建产物与依赖（已由 `.gitignore` 排除）：

| 应打包 | 说明 |
|---|---|
| `etl/` | 采集/清洗/校验脚本 + `raw/` 原始数据 + `output/` 结果 CSV |
| `db/` | `schema.sql`、`data.sql`、`gen_data_sql.py` |
| `backend/src/` | 后端源码（`pom.xml` 一并打包） |
| `frontend/src/`、`frontend/public/`、`index.html`、`vite.config.js`、`package.json` | 前端源码（不含 `node_modules`） |
| `docs/` | 数据来源说明、数据库设计、参考项目总结、答辩预案 |
| `README.md`、`.gitignore` | 说明与忽略规则 |

| 不打包 | 原因 |
|---|---|
| `backend/target/` | Maven 构建产物，受 `.gitignore` 排除；**且构建产物可能残留本地配置**，务必不要提交 |
| `frontend/node_modules/`、`frontend/dist/` | 前端依赖与构建输出 |
| `frontend-backup-v1/` | 改造前整版备份，仅本地留存 |
| `.idea/`、`.vscode/`、`__pycache__/` | IDE 与运行时缓存 |

> 复现方式对方只需：导入 `db/schema.sql` → `db/data.sql` → 起后端（设 `DB_PASSWORD`）→ 起前端。详见上文第三节。