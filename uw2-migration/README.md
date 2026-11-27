# UWealth 数据迁移

`uw2-migration` 用于将老 UnitTrust MSSQL 数据迁移到 UWealth V2 PostgreSQL。

## 目录

- [`unittrust/eod/`](unittrust/eod/)：月末持仓和 Trust 快照迁移。
- [`unittrust/riskprofile/`](unittrust/riskprofile/)：风险测评题库和历史答题记录迁移。
- [`unittrust/ifa/`](unittrust/ifa/)：IFA 和 Branch 组织数据迁移。
- [`unittrust/db.ini`](unittrust/db.ini)：本地数据库连接配置。
- [`unittrust/requirements.txt`](unittrust/requirements.txt)：Python 依赖。

## 环境准备

在仓库根目录执行：

```powershell
cd uw2-migration\unittrust
pip install -r requirements.txt
```

迁移脚本默认读取 `unittrust/db.ini`。配置格式如下，密码不要提交到 Git：

```ini
[mssql]
driver = SQL Server
server = <host>
database = UnitTrust
user = <username>
password = <password>

[postgresql]
host = 127.0.0.1
port = 15432
database = wm
user = wealth
password = <password>
```

环境变量优先于 `db.ini`，支持：

- MSSQL：`MSSQL_DRIVER`、`MSSQL_SERVER`、`MSSQL_DATABASE`、`MSSQL_USER`、`MSSQL_PASSWORD`
- PostgreSQL：`PG_HOST`、`PG_PORT`、`PG_DATABASE`、`PG_USER`、`PG_PASSWORD`

## EOD 快照迁移

脚本位置：`unittrust/eod/migrate_eod_tables.py`。

源表和目标表：

| 源表 | PostgreSQL 目标表 |
|---|---|
| `dbo.TrnClientHoldingEOD` | `eod_service.trn_client_holding_eod` |
| `dbo.TrnTrustEOD` | `eod_service.trn_trust_eod` |
| `dbo.TrnClientBondHoldingEOD` | `eod_service.trn_client_bond_holding_eod` |

目标表必须先由 Fund Service Flyway migration 创建。写入使用组合主键 upsert，同一日期可以重复执行。

### 查看参数

```powershell
python eod\migrate_eod_tables.py --help
```

`--to-date` 是不包含当天的上界。例如迁移 `2026-03-31` 时，上界必须传 `2026-04-01`。

### 迁移前统计

只统计源库，不写 PostgreSQL：

```powershell
python eod\migrate_eod_tables.py `
  --from-date 2026-03-31 `
  --to-date 2026-04-01 `
  --count-only
```

### 迁移单个月末

同时迁移 Holding、Trust 和 Bond Holding：

```powershell
python eod\migrate_eod_tables.py `
  --from-date 2026-03-31 `
  --to-date 2026-04-01 `
  --table all `
  --batch-size 1000
```

只迁移单张表时，将 `--table all` 改为 `--table holding`、`--table trust` 或 `--table bond`。

### 迁移债券每日快照

先运行 Fund Service Flyway `V1.77__bond_holding_eod_setup.sql`。债券表保留 v1 的全部 25 个字段、精度和 `(holding_no, holding_date)` 主键，`BFECode` / `BFESubCode` 按现有 EOD 约定映射为 `bfe_code` / `bfe_sub_code`。

```powershell
python eod\migrate_eod_tables.py --table bond --from-date 2024-07-01 --count-only
python eod\migrate_eod_tables.py --table bond --from-date 2024-07-01 --batch-size 1000
```

Daily AUA 需要每日快照，不要仅导入月末。默认起始日期仍为 `2025-01-01`；导入更早历史必须显式传入 `--from-date`。上面日期来自本次源库最早记录，其他环境应先核对日期范围。按联合主键 upsert，重复执行会更新同一条快照，不增加重复行。

Daily / Monthly AUA 债券金额按确认口径：MYR 展示优先取 `m_total_inv_amount`（投资金额，0 保留），仅为 NULL 时按 `entitled_unit × 历史债券价格 / 100 × 历史 SellRate` 回退。价格及 `DfCounter` 汇率取快照当日或之前的最近记录，汇率缺失沿用现有 AUA 的 1；缺价且无本币金额时，该行不贡献估值金额。配置为非 MYR 时使用目标币种估值，避免直接把 MYR 金额作为其他币种展示。所有债券计入 Bond 和 Total，沿用当前账户权限；只有债券的日期也参与 Daily AUA 分页。Monthly AUA 仅取自然月最后一天的快照，不累加每日金额，也不拿月中记录代替缺失月末。例如债券数据仅到 2025-12-11 时，12 月没有月末债券金额。

数据库查询回归测试位于 Fund Service `DashboardDailyAuaRepositoryTest` 和 `DashboardMonthlyAuaRepositoryTest`。设置 `AUA_TEST_JDBC_URL`、`AUA_TEST_DB_USER`、`AUA_TEST_DB_PASSWORD` 后运行 `mvn test`，测试仅操作连接内临时表并回滚；未配置数据库时跳过该集成测试。

### 批量迁移多个月末

Monthly AUA 只使用自然月最后一天的快照。以下命令逐月迁移 `2025-08-31` 至 `2026-03-31`，不会导入中间的每日数据：

```powershell
$month = [datetime]'2025-08-01'
$lastMonth = [datetime]'2026-03-01'

while ($month -le $lastMonth) {
    $monthEnd = $month.AddMonths(1).AddDays(-1)
    $nextDay = $monthEnd.AddDays(1)

    python eod\migrate_eod_tables.py `
      --from-date $($monthEnd.ToString('yyyy-MM-dd')) `
      --to-date $($nextDay.ToString('yyyy-MM-dd')) `
      --table all `
      --batch-size 1000

    if ($LASTEXITCODE -ne 0) {
        throw "EOD migration failed for $($monthEnd.ToString('yyyy-MM-dd'))"
    }
    $month = $month.AddMonths(1)
}
```

不要直接用 `--from-date 2025-08-01 --to-date 2026-04-01` 代替上述循环；该写法会迁移范围内所有 EOD 日期，而不只是月末。

### 指定本地 PostgreSQL

当 `db.ini` 指向其他环境时，可仅为当前 PowerShell 会话覆盖目标库：

```powershell
$env:PG_HOST = '127.0.0.1'
$env:PG_PORT = '15432'
$env:PG_DATABASE = 'wm'
$env:PG_USER = 'wealth'
$env:PG_PASSWORD = '<local-password>'
```

设置后再执行统计或迁移命令。若出现 `relation "eod_service.trn_client_holding_eod" does not exist`，应先确认目标数据库和 Fund Service Flyway migration，不要在错误数据库中手工建表。

### 测试

```powershell
python -m unittest discover -s eod -p "test_*.py" -v
python -m py_compile eod\migrate_eod_tables.py
```

### 迁移后验证

按实际迁移范围核对 Holding、Trust 和 Bond Holding 的每日快照行数：

```sql
SELECT 'holding' AS source,
       holding_date::date AS snapshot_date,
       COUNT(*) AS row_count
FROM eod_service.trn_client_holding_eod
GROUP BY holding_date::date
UNION ALL
SELECT 'trust',
       trust_date::date,
       COUNT(*)
FROM eod_service.trn_trust_eod
GROUP BY trust_date::date
UNION ALL
SELECT 'bond',
       holding_date::date,
       COUNT(*)
FROM eod_service.trn_client_bond_holding_eod
GROUP BY holding_date::date
ORDER BY snapshot_date, source;
```

验证要求：

- 源表和目标表的同日行数一致。
- 使用月末迁移命令时，快照日期应为自然月最后一天；Daily AUA 的债券迁移需保留范围内所有每日快照。
- 重复执行后行数不增加。
- Advisor Dashboard 的 Monthly AUA 月份与迁移月份一致，并遵守最近 12 个完整月份的查询范围。
- Daily AUA 的 Bond 金额应与当前用户账户范围内的债券快照汇总一致。

债券源库统计（MSSQL）与目标库统计（PostgreSQL）可分别执行以下 SQL 对账；两端应使用相同日期范围：

```sql
-- MSSQL：示例范围包含 2024-07-01，不包含 2025-12-12。
SELECT CAST(holding_date AS date) AS snapshot_date,
       COUNT_BIG(*) AS row_count,
       SUM(m_total_inv_amount) AS m_total_inv_amount,
       COUNT_BIG(*) - COUNT_BIG(m_total_inv_amount) AS missing_m_amount_rows
FROM dbo.TrnClientBondHoldingEOD
WHERE holding_date >= '2024-07-01' AND holding_date < '2025-12-12'
GROUP BY CAST(holding_date AS date)
ORDER BY snapshot_date;
```

```sql
-- PostgreSQL：对应相同范围，迁移只复制原值，不计算或回填估值。
SELECT holding_date::date AS snapshot_date,
       COUNT(*) AS row_count,
       SUM(m_total_inv_amount) AS m_total_inv_amount,
       COUNT(*) FILTER (WHERE m_total_inv_amount IS NULL) AS missing_m_amount_rows
FROM eod_service.trn_client_bond_holding_eod
WHERE holding_date >= DATE '2024-07-01' AND holding_date < DATE '2025-12-12'
GROUP BY holding_date::date
ORDER BY snapshot_date;
```

## Risk Profile

目录：[`unittrust/riskprofile/`](unittrust/riskprofile/)

- 题库通过初始化 SQL 写入。
- 历史答题记录通过迁移脚本导入。

## IFA 和 Branch

目录：[`unittrust/ifa/`](unittrust/ifa/)

```powershell
cd uw2-migration\unittrust
python ifa\ifa_branch_migration.py migrate
```
