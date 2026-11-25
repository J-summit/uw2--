### 7. op api uwv2 

#### 1. API-currency_conversion

 CN + DN  follow v1 api

dev

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "CURRENCY_CONVERSION",
  "version": "1.0",
  "requestId": "doc-op-currency-conversion-01",
  "timestamp": 1793592000000,
  "request": [
    {
      "OP_PK_ID": "STM*250906507",
      "UW_order_no": "OD250924102224000001",
      "client_code": "V02000WW",
      "BFECode": "A13AD",
      "branch": "004",
      "fund_id": "CUR*MYR*USD*MBBEMYKL",
      "fund_currency": "USD",
      "nav": 0,
      "net_amount": 23582,
      "m_net_amount": 98384.1,
      "unit": 0,
      "currency": "USD",
      "currency_rate": 4.24052,
      "m_currency_rate": 0.239693192713327,
      "remark": "FRX: UT",
      "type": "CN",
      "workflow_code": "WF00000010",
      "ref_no": "",
      "dividend_date": null,
      "ip_address": "169.254.64.228"
    },
    {
      "OP_PK_ID": "STM*250906507X",
      "UW_order_no": "OD250924102224000002",
      "client_code": "V02000WW",
      "BFECode": "A13AD",
      "branch": "004",
      "fund_id": "CUR*MYR*USD*MBBEMYKL",
      "fund_currency": "MYR",
      "nav": 0,
      "net_amount": 100000,
      "m_net_amount": 100000,
      "unit": 0,
      "currency": "MYR",
      "currency_rate": 4.24052,
      "m_currency_rate": 1,
      "remark": "FRX: UT",
      "type": "DN",
      "workflow_code": "WF00000010",
      "ref_no": "",
      "dividend_date": null,
      "ip_address": "169.254.64.228"
    }
  ]
}
```

response

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": [
    {
      "OP_PK_ID": "STM*250906507",
      "UW_order_no": "OD250924102224000001",
      "client_code": "V02000WW",
      "BFECode": "A13AD",
      "branch": "004",
      "fund_id": "CUR*MYR*USD*MBBEMYKL",
      "fund_currency": "USD",
      "nav": 0,
      "net_amount": 23582,
      "m_net_amount": 98384.1,
      "unit": 0,
      "currency": "USD",
      "currency_rate": 4.24052,
      "m_currency_rate": 0.239693192713327,
      "remark": "FRX: UT",
      "type": "CN",
      "workflow_code": "WF00000010",
      "ref_no": "",
      "dividend_date": null,
      "ip_address": "169.254.64.228"
    },
    {
      "OP_PK_ID": "STM*250906507X",
      "UW_order_no": "OD250924102224000002",
      "client_code": "V02000WW",
      "BFECode": "A13AD",
      "branch": "004",
      "fund_id": "CUR*MYR*USD*MBBEMYKL",
      "fund_currency": "MYR",
      "nav": 0,
      "net_amount": 100000,
      "m_net_amount": 100000,
      "unit": 0,
      "currency": "MYR",
      "currency_rate": 4.24052,
      "m_currency_rate": 1,
      "remark": "FRX: UT",
      "type": "DN",
      "workflow_code": "WF00000010",
      "ref_no": "",
      "dividend_date": null,
      "ip_address": "169.254.64.228"
    }
  ]
}
```



#### 2.API-auto_withdrawal


CN + WD，参考 v1 `/OP/auto_withdrawal`。

业务场景

OP 通知一笔 Non-Wrap 账户的新增贷记金额，UW 先创建已完成 CN（WF10），再创建待处理 WD（WF04），将这笔 CN 资金全部分配给 WD，然后向 OP 发起提款请求。v1 使用传入的 `UW_order_no` 作为 CN 单号，另行生成 WD 单号；账号字符串必须包含 `WWN`。

这不是普通 Non-Wrap 赎回完成后必然执行的流程。普通赎回生成原 S 对应的 AD 流水；本接口由 OP 单独通知。WD=WF04 表示待处理，不表示已经打款到银行。

实际数据库 OP RawData

**未查到本接口的真实原始 JSON，不能提供从实际数据库提取的 auto_withdrawal demo。** 2026-11-02 只读复查 `UnitTrust.dbo.MstOPRawData`：

| 查询项 | 实际结果 |
| --- | --- |
| 入站 `OP_API - AUTO_CN` | 0 条 |
| 出站 `TRANSACTION - WDI` | 0 条 |
| 标签包含 AUTO、WDI 或 withdraw | 0 条 |
| 订单表中 `order_type='WD' AND created_by='OP'` | 0 条 |
| RawData 总量 / 最新 created_at | 508,214 条 / 2026-04-12 07:29:43.407 |

以上仅代表当前可访问的历史库。本节没有用普通 CN、普通 WD 或第 1 节换汇 JSON 冒充自动提款原始记录；如后续取得真实日志，应原文引用 `content` 并附 RawData ID，不修改字段和值。

只读复查 SQL（返回原文；本次结果为空）：

```sql
SELECT ID, raw_data_type, created_at,
       CAST(content AS nvarchar(max)) AS content
FROM UnitTrust.dbo.MstOPRawData
WHERE raw_data_type IN ('OP_API - AUTO_CN', 'TRANSACTION - WDI')
ORDER BY ID;
```

##### 补充排查：数据库来源、实际调用及 CN/WD 关联（2026-11-02）

**可以查到真实 CN 与 WD 的资金关联，但尚未找到由 auto_withdrawal 创建的配对。代码确实写日志；当前缺少的是这个接口的执行证据，不能把“查不到”直接解释为“生产从未调用”。**

**1. 查询的数据库是备份恢复库，已取得恢复历史证据。**

| 核对项 | 实际结果 |
| --- | --- |
| 当前查询连接 | `10.1.6.177:1433 / UnitTrust` |
| SQL Server 返回实例名 | `04a1a5b0f50a` |
| 本库恢复时间 | `2026-04-15 07:47:18.740` |
| 源备份实例 / 数据库 | `UMY002S02007VM / UnitTrust` |
| 源备份开始 / 完成时间 | `2026-04-12 22:00:03` / `2026-04-12 22:19:08` |
| RawData 最新记录 | `2026-04-12 07:29:43.407` |
| 本地 v1 WebAPI 默认数据库配置 | `10.10.20.212 / UnitTrust`，与当前查询端点不同 |
| 直接核对 v1 配置库 | 1433 端口可达，但 SQL 连接尝试未在限定时间内返回结果；未取得该库数据 |
| 另一条已配置 MSSQL 连接 | `UnitTrust_0917_v7_baseline`，本次同样未取得 SQL 结果；不能说该库也没有记录 |

恢复来源由 `msdb.dbo.restorehistory` 与 `msdb.dbo.backupset` 关联取得，时间均按源字段原值保留。配置来源为 [v1 database.php:78](C:/workspace/mar-fund/UnitTrustMYWebAPI/UnitTrustMYWebAPI/application/config/database.php:78)。本地配置不等于已核实的当前生产部署配置；TCP 端口可达也不等于已成功登录数据库。因此本次的零记录结论只适用于上述恢复库，不能外推到 2026-04-12 之后的生产调用。

**2. 日志标签已按源码和全表分组复核，不是只搜错了 API 名称。**

| 标签或排查条件 | 记录数 | 说明 |
| --- | ---: | --- |
| `OP_API - AUTO_CN` | 0 | auto 入站日志，SP 执行前写入 |
| `TRANSACTION - WDI` | 0 | auto 向 OP 发送提款后的日志 |
| `OP_API - UpOrdFrOP` | 51,767 | 普通订单回传与换汇共用 |
| `TRANSACTION - WD` | 4,699 | 普通提款出站日志，不是 WDI |
| `OP_API - WD` | 4,483 | 提款结果回调，不等于 auto 创建记录 |
| `content` 含 auto_withdrawal、AUTO_CN 或 TRANSACTION - WDI | 0 | 补充检查正文标记，不能代替完整 HTTP 访问日志 |
| SysErrorLogAPI 含 Automated 备注或自动提款过程名 | 0 | 未找到相关过程错误；不覆盖入口拦截、PHP 异常或错误邮件 |

`raw_data_type` 为 varchar(20)，两个 auto 标签分别长 16、17 字符，均能容纳；未发现同名表位于另一个 schema，实际表为 `dbo.MstOPRawData`。本库 `usp_AutomatedWithdrawal` 的创建/修改时间为 `2025-07-03 17:24:45.173`，证明恢复库内已有该过程，不能据其存在推断执行过。

**3. 实际 order 中存在 CN 与 WD，下面是可追溯的真实关联。**

当前库 CN 共 **10,095** 笔，其中 OP 创建 **7,274** 笔；WD 共 **7,744** 笔，其中 OP 创建 **0** 笔。按 `WD → TrnOrderPayment → TrnTrustItem → CN` 查询，共 **956** 笔 WD 使用过 **1,236** 笔 CN 的资金，对应 **2,277** 条关联行。不能将这些关联直接认定为 auto。

| 字段 | 实例 A | 实例 B |
| --- | --- | --- |
| CN 单号 | `OD260205165949019707` | `OD260106195406004502` |
| CN 创建时间 | `2026-02-05 16:58:54.520` | `2026-01-06 19:54:07.363` |
| CN 当前状态 / 创建人类别 | WF10 / OP | WF10 / OP |
| CN trust_item_no | `TI260205165854520818` | `TI260106195407362123` |
| WD 单号 | `OD260410111002949568` | `OD260409140603540381` |
| WD 创建时间 | `2026-04-10 11:10:02.953` | `2026-04-09 14:06:03.550` |
| WD 最早工作流 / 当前状态 | WF02 / WF10 | WF04 / WF10 |
| WD 创建人类别 | 非 OP 用户 | 非 OP 用户 |
| Payment.workflow_code | WF02 | WF04 |
| 关联核对 | 同客户，Payment 指向上述 CN Item | 同客户，Payment 指向上述 CN Item |
| WDI 备注 | 无 | 无 |

这些是实际表记录的字段摘录，不是 OP 原始 JSON；省略具体操作人和客户身份。两组 CN 均早于 WD 数月，属于已有 CN 资金被后续提款使用。第二组虽然从 WF04 开始，也不能认定为 auto。

进一步放宽创建人条件，只按“同客户、同币种、同创建时间、净额等额反向、Payment 关联”找 CN/WD，结果仍为 **0 组**；任意订单备注包含 WDI 的记录也为 **0**。按当前 v1 实现，没有找到成功生成的 auto 配对；异常造成的部分写入、未知旧版本或后续删除仍不能仅靠这些条件穷尽。

**4. 两组真实 CN/WD 对应的普通调用日志也能查到。**

| 实例 | 环节 | RawData ID / 标签 | created_at |
| --- | --- | --- | --- |
| A | CN 入站，payload.type=CN | `459528` / `OP_API - UpOrdFrOP` | `2026-02-05 16:58:54.520` |
| A | WD 出站 | `507414` / `TRANSACTION - WD` | `2026-04-10 11:26:13.687` |
| A | WD 回调 | `507583` / `OP_API - WD` | `2026-04-10 15:13:29.260` |
| B | CN 对应的入站记录 | `434439` / `OP_API - UpOrdFrOP` | `2026-01-06 19:54:07.363` |
| B | WD 出站 | `506550` / `TRANSACTION - WD` | `2026-04-09 14:06:04.967` |
| B | WD 回调 | `506705` / `OP_API - WD` | `2026-04-09 15:28:54.310` |

以上按真实订单号在 content 中关联取得，证明这些普通 CN/WD 有已保存的请求/回调记录。UpOrdFrOP 不保留独立 HTTP 入口，不能单凭该标签区分 update_order_from_OP 与 currency_conversion；这些记录也不能作为 AUTO_CN/WDI 原文替代。

**5. 为什么 auto 没有记录：已证实的边界与仍未确认的原因。**

- v1 [mdl_OP.php:1093](C:/workspace/mar-fund/UnitTrustMYWebAPI/UnitTrustMYWebAPI/application/models/mdl_OP.php:1093) 在满足 WWN 条件并准备好 trust_no 后、执行 SP 之前写 AUTO_CN；[第 1161 行](C:/workspace/mar-fund/UnitTrustMYWebAPI/UnitTrustMYWebAPI/application/models/mdl_OP.php:1161) 写 WDI。日志方法确实执行 INSERT，不是注释代码。只发生在后续建单阶段的失败，不能单独解释前置入站日志也消失。
- 本地 WebApp [config.php:453](C:/workspace/mar-fund/UnitTrustMYWebApp/UnitTrustMYWebApp/application/config/config.php:453) 开启 CSRF，排除列表有 update_order_from_OP、currency_conversion，却没有 auto_withdrawal。框架 [Security.php:208](C:/workspace/mar-fund/UnitTrustMYWebApp/UnitTrustMYWebApp/system/core/Security.php:208) 会拒绝未通过 CSRF 校验的 POST。这是一个代码可确认的潜在入口阻断点；未取得部署配置和对应访问日志，尚不能认定它实际导致了零记录。
- 本地 WebApp/WebAPI 的 `application/logs` 均为空；未取得部署服务器 IIS/HTTP access 日志或 OP 发送记录，不能确认是否调用过、是否被入口拒绝或是否在写日志前异常。恢复库 Query Store 未开启，不能据此恢复该过程的历史执行次数。
- WebApp controller 返回的 `Data Passed: ...` 是收到 JSON 后的回显，没有逐项核验落表结果；即使将来拿到这类响应，也不能单独当作入库成功证明。

**目前能确定的是：恢复库内有普通 CN/WD 关联及调用日志，没有 auto 专属日志、WDI 订单或符合本实现的同次建单配对。没有足够证据把原因最终定为“从未调用”“被 CSRF 拦截”或“生产写入了另一库”。** 后续闭合原因需要取得部署实例实际数据库配置，以及同一请求的 OP 发送、HTTP 访问/PHP 日志；本轮只做只读检查，没有触发交易或修改数据。

以下只读 SQL 可直接复查上面两组真实资金关联：

```sql
SELECT cn.order_no AS cn_order_no, cn.created_at AS cn_created_at,
       ti.trust_item_no, wd.order_no AS wd_order_no,
       wd.created_at AS wd_created_at, wd.workflow_code AS wd_current_workflow,
       CASE WHEN wd.created_by = 'OP' THEN 'OP' ELSE 'NON_OP_USER' END AS wd_creator_category,
       first_history.workflow_code AS wd_first_workflow,
       p.workflow_code AS payment_workflow
FROM UnitTrust.dbo.TrnOrder wd
JOIN UnitTrust.dbo.TrnOrderPayment p ON p.order_no = wd.order_no
JOIN UnitTrust.dbo.TrnTrustItem ti ON ti.trust_item_no = p.trust_item_no
JOIN UnitTrust.dbo.TrnOrder cn ON cn.order_no = ti.order_no AND cn.order_type = 'CN'
OUTER APPLY (
    SELECT TOP (1) h.workflow_code
    FROM UnitTrust.dbo.TrnWorkFlowHistory h
    WHERE h.order_no = wd.order_no
    ORDER BY h.date_added, h.created_at, h.workflow_code
) first_history
WHERE wd.order_type = 'WD'
  AND wd.order_no IN ('OD260410111002949568', 'OD260409140603540381')
ORDER BY wd.created_at DESC;
```

v2 实现状态

本地 `wealth-fund-service` 的 `OpCommandType` 尚无 `AUTO_WITHDRAWAL`，也未找到对应 Handler；按当前分派代码会进入 Unsupported command type 分支。以下仅为按第 1 节外层格式整理的**待实现演示**，不代表 dev 地址已支持此命令，也不是实测通过的接口记录。本次没有发送交易请求。

dev（沿用第 1 节地址；AUTO_WITHDRAWAL 支持情况未实测）

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request（合成演示，非 OP RawData 原文；request 为单对象）

以下业务字段依据 v1 `mdl_OP.auto_withdrawal` 构造，所有账号、单号、金额均为演示值。`AUTO_WITHDRAWAL` 是待新增命令名。

```json
{
  "type": "AUTO_WITHDRAWAL",
  "version": "1.0",
  "requestId": "doc-op-auto-withdrawal-synthetic-01",
  "timestamp": "1793592000000",
  "request": {
    "OP_PK_ID": "SAMPLE-AUTO-01",
    "UW_order_no": "OD-SAMPLE-AUTO-01",
    "client_code": "S00001WWN",
    "BFECode": "ADV01",
    "branch": "001",
    "net_amount": 500,
    "gross_amount": 500,
    "m_net_amount": 500,
    "m_gross_amount": 500,
    "currency": "MYR",
    "currency_rate": 1,
    "remark": "Synthetic automatic withdrawal demo",
    "ip_address": "192.0.2.10"
  }
}
```

v1 不要求在这个对象中传 `type=CN/WD` 或 `workflow_code`，两单类型和初始状态由接口生成。上述 MYR 500 对应 CN 入账 500、WD 申请提款 500；v1 实际按 `net_amount/m_net_amount` 记账，虽然接收 gross 字段，自动提款存储过程未用 gross 字段计算金额。

response（建议的成功结构，待实现；非真实返回、非数据库记录）

当前没有可引用的 v2 成功响应。以下是设计演示：外层沿用第 1 节格式，`data` 中字段为建议合同，需在实现时落实；不能作为当前接口已返回这些字段的证据。

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": {
    "cnOrderNo": "OD-SAMPLE-AUTO-01",
    "wdOrderNo": "OD-SAMPLE-WD-01",
    "workflowCode": "WF00000004",
    "dispatchStatus": "PENDING"
  }
}
```

这里的演示成功只表示本地 CN/WD 已创建；`PENDING` 表示待发送 OP，不能表示银行提款完成。真实 request/response 仍待取得，示例不能登记为 OP 原始数据。

代码与数据依据：[v1 auto_withdrawal](C:/workspace/mar-fund/UnitTrustMYWebAPI/UnitTrustMYWebAPI/application/models/mdl_OP.php:1059)、[v2 命令枚举](../../wealth-fund-service/src/main/java/tech/tongyu/wealth/fund/op/enums/OpCommandType.java)、[v2 命令分派](../../wealth-fund-service/src/main/java/tech/tongyu/wealth/fund/op/OpCommandDispatcher.java)、[详细业务分析及数据库证据](../../wealth-doc/integration/op-legacy-four-api/README.md)。
