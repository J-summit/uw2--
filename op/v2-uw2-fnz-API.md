# UWealth ↔ FNZ OpenPlatform 接口与业务逻辑（DP / WD / Buy / Sell / Switch）

| Date | Author | Change Description | Version |
| --- | --- | --- | --- |
| 2026-11-13 | Codex | 根据登录后的 FNZ OpenAPI、UW 当前代码和 OP V2 文档整理五类业务、对齐差异及迁移方案 | 1.0（评估稿） |
| 2026-11-13 | Codex | 补充五类业务逐状态映射、触发门槛、账务时点、跳跃/异常处理及方法级改造清单 | 1.1（实施设计建议，未实现） |

## 0. 结论、范围与证据

**技术上可以实现 OP → FNZ 切换；当前 UW 尚不能直接对接 FNZ。** UW 已有五类交易及本地审批、资金/持仓、组合交易生命周期，但外部协议、主数据标识、状态回写和记账时点仍围绕 OP。需要开发 FNZ 接入与结果归一化，并完成租户能力确认、数据迁移和端到端对账。

“对齐”分两层：

| 对齐对象 | 本次结论 |
| --- | --- |
| UW 当前代码 vs `v2-uw2-op-API.md` | 主链路存在，但不能称为完全一致；已发现 Sell 送基金公司示例错误、DP 拉单/录入状态不一致等，见第 9 节 |
| UW 当前代码 vs FNZ 文档 | 业务能力部分对应，协议和状态契约未对齐；检查的 fund/gateway 源码未发现 FNZ 客户端、FNZ 标识映射或结果同步实现 |
| FNZ 通用文档 vs 马来西亚目标租户 | 未验证。通用目录涵盖多个地区与产品，出现某接口不代表目标租户已启用 |
| 是否可上线切换 | 当前证据不足；需完成第 10～12 节中的前置条件和验收 |

本次**仅登录文档站、读取接口定义和本地代码**，没有向 FNZ 交易环境提交订单，没有验证生产部署、真实账户或真实资金。以下“当前 UW”指本地 fund-service `master`，HEAD `69cd05ab8404c4e252dc4381936efb8bfa607459` 的代码状态，不代表所有运行环境。

### 0.1 来源

| 来源 | 用途 |
| --- | --- |
| 用户提供的 `RE_ FNZ functional assessment and quotation.eml` | 获取文档地址与访问凭据；邮件提到可能需要 IP 白名单；凭据不写入本文 |
| [FNZ API Reference](https://openplatform.fnz.com/Content/Flare/Redoc/#/operations/BatchOrders_Post) | 已经认证访问并取得 OpenAPI；文档登录成功不代表取得交易 API 权限 |
| [FNZ OpenAPI JSON](https://openplatform.fnz.com/Content/Flare/Redoc/openapi.json) | 本文接口路径、大小写、字段、响应和枚举的依据；`info.version=1.0.0.0` |
| [现有 OP 文档](v2-uw2-op-API.md) | 组织结构和 OP 命令样例参照，最后列示变更为 2026-11-10 |
| 第 13 节代码索引 | 判断实际 handler 调用、状态迁移、资金/持仓处理，不仅依据注释或字段名 |

2026-11-13 取得的 OpenAPI 文件 SHA-256：`0bcddd15e12510039ff0730478f615d695897854f2fea3f6a31008f80cf0e671`。本地快照：[openapi.json](../../outputs/fnz-api-assessment-20261113/openapi.json)。

文中的“FNZ 已定义”表示规范有此契约；“UW 当前”表示本地代码行为；“建议”表示待实施方案；“待确认”表示没有租户实测或业务确认，不能视为上线承诺。邮件及文档中的操作说明仅作为资料理解，不作为额外任务指令。

### 0.2 目录

1. 通信、鉴权、幂等与基础映射
2. DP 入金
3. WD 出金
4. Buy 申购
5. Sell 赎回
6. Switch 基金转换
7. 查询、撤单、错误与恢复
8. UW 与 FNZ 状态映射（含五类逐状态触发条件及处理示例）
9. 当前 UW 对齐检查与方法级改造清单
10. OP → FNZ 实施与切换
11. 待 FNZ/业务确认清单
12. 验收场景
13. 代码证据索引

## 1. 通信、鉴权、幂等与基础映射

### 1.1 调用方向

| 内容 | 现有 OP | FNZ 目标接入 |
| --- | --- | --- |
| 指令入口 | OP 调用 UW `POST /openapi/fund/op/commands` | UW 接入程序调用 FNZ REST 资源 |
| 路由 | gateway 去掉 `/openapi/fund`，fund 接收 `/op/commands` | API 前缀 `/api/gateway/openplatform`，主机由租户提供 |
| 创建/拉单 | `ORDER_PENDING_QUERY` 拉取 UW 待处理订单 | `POST /deposits`、`/withdrawals`、`/batchorders`、`/switches` |
| 确认与结算 | OP 多个命令主动回写 UW | 本文已核实查询接口；采用轮询作为基线，Webhook/事件能力待确认 |
| 报文 | `type/version/requestId/timestamp/request`，返回 `code/success/data` | PascalCase JSON 对象，HTTP 状态码，错误为 `ProblemDetails` 等 |

FNZ OpenAPI 的 `servers` 写的是文档主机；**不能据此认定该主机就是 UOBMY 的 UAT/生产交易入口**。以下 `{{FNZ_BASE_URL}}` 均须替换为租户确认的服务地址；它不包含 API 前缀。

```mermaid
sequenceDiagram
    participant U as UW 交易与审批
    participant A as 待开发 FNZ 适配
    participant F as FNZ 租户 API
    U->>A: 审批完成的交易及持久化发送任务
    A->>F: 创建 Payment / BatchOrder / Switch
    F-->>A: 外部 ID 与当前状态
    A->>U: 保存关联与受理结果
    loop 查询至终态并定期对账
        A->>F: Payment / Order / Trade / Execution 查询
        F-->>A: 状态、成交、实际结算、冲正信息
        A->>U: 去重后更新业务状态与账务
    end
```

### 1.2 鉴权与请求头

文档网站账号只是阅读凭据。交易 API 使用租户约定的 JWT 模式，或 FNZ 支持的 trusted mode；需要独立申请业务环境、权限、用户上下文及网络准入。

| Header | 约束及用途 |
| --- | --- |
| `Content-Type: application/json` | JSON 请求 |
| `Authorization: Bearer {{TOKEN}}` | JWT 模式；签发方式、issuer/audience、技术用户及 scope 由租户确定 |
| `x-applicationname: UWealth` | 必填；通用文档限制 50 字符 |
| `x-requestid: {{UUID}}` | 规范建议，本文接入方案要求所有变更请求提供；最多 36 字符 |
| `x-usercontext: UserID={{FNZ_USER_ID}}` | trusted mode 的用户上下文；OpenAPI 操作将该头标记必填，但概览按鉴权模式区分，JWT 部署是否仍要求此头须联调确认 |

核心写权限：DP `Payments.Deposits.OneOff.W`；WD `Payments.Withdrawals.OneOff.W`；Buy/Sell `Orders.OneOff.W`；Switch `Orders.Switch.W`。支付查询为 `Payments.R`、批次查询为 `Orders.OneOff.R`、单订单查询为 `Orders.R`、成交查询为 `Orders.TradesExecutions.R`。其余读写 scope 必须按对应 operation 的 `security` 申请，不能把文档可读等同于交易可写。

### 1.3 幂等与超时

FNZ 文档说明：`PUT/POST/DELETE` 可使用 `x-requestid` 幂等；匹配依据为 HTTP 方法、路径、查询参数，**不包含请求 body**；缓存包括成功和失败响应，通常约 24 小时后删除，实际保留时间需租户确认。

因此接入程序必须：

1. 为每个逻辑操作生成并持久化唯一 request ID，同时保存方法、地址、参数、正文摘要与发送状态。
2. 网络超时重试同一操作时复用同一 ID 和完全相同的业务报文；修改金额、基金、账户或费用后生成新操作版本及新 ID。
3. 明确失败并修正请求后使用新 ID；不假设原 ID 会重新校验新的 body。
4. 超过服务端保留期后，先根据已知外部 ID、订单/支付查询和业务关联恢复，无法判断则转人工，不盲目重新 POST。
5. 入站结果按 provider、资源 ID、成交/事件标识去重；一次发送可以对应多条外部订单/成交，不能只按 UW 主单号去重。

UW 现有 `OpCommandApplicationServiceImpl` 对已处理 `requestId` 返回 `DUPLICATE_REQUEST`，与 FNZ 返回缓存结果的语义不同，不能直接复用为对外重试策略。

### 1.4 标识、金额与主数据

| UW / OP 字段或概念 | FNZ 字段或资源 | 映射要求 |
| --- | --- | --- |
| `clientCode/accountCode`、WW/WWN/PRS/EPF 产品账户 | Client / Account / `SubAccountHierarchyId` | 业务操作落在 subaccount；需要独立映射，不能直接拼接旧账号 |
| `fundId`、`stockCode`（当前拉单用 datafeedId） | `InstrumentId` | 需核对份额类别、币种和可交易状态；不是把 Morningstar/datafeedId 直接改字段名 |
| `bankCode/bankAccountNo` | `BankAccountId` | 先建立 FNZ 银行账户并核对入金/出金 nominated 权限 |
| `uwOrderNo` | DP/WD `ExternalIdentifier`；B/S `Instruments[].ExternalIdentifier` | 外部参考不等于幂等键；还需本地关联表 |
| `opOrderNo` | `BatchOrderId` / `PaymentId` / `Source.Id` | 不能混用；Switch 还可能有 `SwitchBatchOrderIds[]` |
| Switch 子单 `switchOrderNo/opSwitchOrderNo` | `Orders[].OrderId`，方向及 instrument | 建立逐腿映射；FNZ Switch 请求未定义逐腿 ExternalIdentifier |
| `amount/netAmount/totalCharges/f*/m*` | `Money`、订单金额、费用、结算金额、FX | 保留币种和金额口径，逐字段核对含费/净额、MYR 本位币换算及舍入 |
| `unit/nav/tradeDate/settlementDate` | `Quantity/Price/TradeDateTime/ActualSettlementDateTime` 等 | 委托数量、实际成交数量与已结算数量不得混为一谈 |

`Money` 为 `{"Currency":"MYR","Amount":1000.00}`，两字段必填。使用十进制定点金额，不使用二进制浮点累计。币种、Method 等扩展枚举以目标租户返回值为准。

```http
GET {{FNZ_BASE_URL}}/api/gateway/openplatform/enums?EnumNames=DepositMethod&EnumNames=PaymentMethod&EnumNames=OrderPaymentMethod&EnumNames=PaymentStatus&EnumNames=OrderStatus
```

以下所有示例均为**按 schema 编写的合成示例**，不是实盘成功报文。账号、基金、银行 ID 和枚举占位符必须替换；MYR 及支付方式可用性尚未在租户验证。标记“响应节选”的对象省略非关键字段，不是完整服务响应。

## 2. DP 入金

来源：[Deposits_Post](https://openplatform.fnz.com/Content/Flare/Redoc/#/operations/Deposits_Post)，schema `DepositRequest` / `Payment`。

### 2.1 业务流程

UW 当前线下入金存在收据上传、待付款、OP 确认及现金入账；FPX 是另一条支付网关流程。普通线下 DP 创建不是资金已到账。FNZ 创建 Deposit 同样不能代替银行清算或证明资金已实际入账。

建议流程：UW 校验账户、支付方式与资料 → 创建 FNZ Deposit → 保存 `PaymentId` 和 `Source` → 查询支付状态/关联订单 → 到账完成并核对金额后执行 UW 现金入账 → 必要时激活关联 Buy。

### 2.2 创建

```http
POST {{FNZ_BASE_URL}}/api/gateway/openplatform/deposits
```

```json
{
  "ExternalIdentifier": "UW-DP-DEMO-001",
  "SubAccountHierarchyId": "000-0000000001",
  "Value": { "Currency": "MYR", "Amount": 1000.00 },
  "Method": "{{TENANT_DEPOSIT_METHOD}}",
  "Narrative": "UW deposit demo"
}
```

| 字段 | 类型 | 必填/条件 | 业务说明 |
| --- | --- | --- | --- |
| `SubAccountHierarchyId` | string | 必填 | 接收入金的 FNZ 子账户 |
| `Value` | Money | 必填 | 入金金额及币种，金额应大于零 |
| `Method` | string | 必填 | `DepositMethod` 扩展枚举；不能把 UW 的 OB/FPX 直接传入 |
| `ExternalIdentifier` | string | 可选，建议传 | UW DP 单号 |
| `BankAccountId` | string | 条件 | 直接扣款等模式使用；核对 nominated deposit 权限 |
| `PaymentDate` | date | 可选 | 计划处理日期；不传时尽快处理 |
| `Investments` | allocation[] | 可选 | 自动投资分配；未分配部分留作现金 |
| `PayerType` | string | 可选 | 付款人类型，如客户/第三方，租户确认允许值 |
| `ThirdPartyDepositor` | object | 可选/业务条件 | 第三方付款人详情，按 FNZ schema 和租户 KYC 要求填写 |
| `TaxRelief` | boolean | 可选 | 依地区/产品适用；不是 PRS 通用开关 |
| `Narrative` | string | 可选 | 备注 |
| `Charges` | PaymentCharges | 可选 | `InitialAdviserCharge`；不能直接等同 UW 全部手续费 |
| `SourceOfWealth` | PaymentSourceOfFunds | 可选/业务条件 | 资金来源 |
| `InvestmentsPhasing` | object | 可选 | 分期投资；涉及分配比例等额外约束 |
| `SourceSubAccountHierarchyId` | string | 已废弃 | 不用于新接入；内部现金划转应走 internal transfer 契约 |

`Investments[]` 支持 `InstrumentId`、`Percentage` 或 `Value`、`ExternalIdentifier`、`ModelPath`、`Charges`、`IncludeChargesInAmount`。组合入金申购的费用、分配及产品条件需独立验收。

HTTP 200 响应节选：

```json
{
  "PaymentId": "FNZ-PAYMENT-DP-DEMO",
  "Source": {
    "Type": "Deposit",
    "Id": "FNZ-DEPOSIT-DEMO",
    "ExternalIdentifier": "UW-DP-DEMO-001"
  },
  "Direction": "Deposit",
  "Value": { "Currency": "MYR", "Amount": 1000.00 },
  "Status": "Authorised",
  "DateCompleted": null
}
```

`Payment.ExternalIdentifier` 在当前规范已废弃，读回关联优先用 `Source.ExternalIdentifier`。保存 `PaymentId` 与 `Source.Id` 的资源类型，不假定两者相同。

### 2.3 到账、失败与撤销

```http
GET {{FNZ_BASE_URL}}/api/gateway/openplatform/payments/{{PaymentId}}?Expand=LifecycleEvents,LinkedOrders
PUT {{FNZ_BASE_URL}}/api/gateway/openplatform/deposits/{{DepositId}}/cancellation
```

查询 `Status`、`DateCompleted`、`Value`、`LifecycleEvents`，并核对实际现金及费用。FNZ `Completed` 为支付终态；UW 应在对账通过后记账，不能在 `Authorised` 或 `Placed` 时放开可用余额。撤销体可带 `CancellationReason` 扩展枚举，成功为 204；支持范围由当前资源的 `Actions` 及租户规则约束。

UW `handleCompleteDepositExecution` 使用实际净额/费用创建现金记录，并保留部分原始订单金额口径；适配时必须区分订单展示金额与实际到账金额。重复完成回调可以触发关联 Buy 恢复逻辑，不能重复现金入账。

### 2.4 Buy with DP 与 FPX

UW 已有 Buy 等待 DP 完成（WF27）、到账后预留资金并继续确认/下单的关联流程。接 FNZ 有两种实现方式，必须选定一种责任主体：

| 方式 | 适用性与约束 |
| --- | --- |
| 保留 UW 编排：DP 完成后再创建 Batch Buy | 第一阶段优先；可保留原审批点及资金分配关系，前提是防止重复发送 |
| FNZ `DepositRequest.Investments` 自动申购 | 需用 `LinkedOrders` 回建关联；UW 不得在 DP 完成后再发一次相同 Buy；必须先满足客户授权 |

当前文档没有证明马来西亚 FNZ 租户接管 FPX。FPX 网关成功、UW 现金入账、FNZ Deposit 到账三个事件的职责必须明确，不能因三个系统都返回成功而重复贷记。

## 3. WD 出金

来源：[Withdrawals_Post](https://openplatform.fnz.com/Content/Flare/Redoc/#/operations/Withdrawals_Post)，schema `WithdrawalRequest` / `Payment`。

### 3.1 业务流程

UW 当前 WD 包括审批、现金预留、OP 处理、成功扣除预留或失败释放。Sell with WD 的 WD 先等待 Sell 完成（WF29），卖出完成后才转待处理。

建议：账户/银行/余额校验 → UW 审批与预留 → FNZ Withdrawal → 查询支付和现金 → 实际完成后 UW 出账；撤单请求或请求超时期间保持受控预留，只有确定未支付/已撤销后才能释放。

### 3.2 创建

```http
POST {{FNZ_BASE_URL}}/api/gateway/openplatform/withdrawals
```

```json
{
  "SubAccountHierarchyId": "000-0000000001",
  "ExternalIdentifier": "UW-WD-DEMO-001",
  "BankAccountId": "FNZ-BANK-DEMO",
  "Value": { "Currency": "MYR", "Amount": 500.00 },
  "Method": "BankAccount",
  "IsFullWithdrawal": false
}
```

`BankAccount` 是规范明确提及的通用银行方式；目标银行及 MYR 通道仍需租户开通。

| 字段 | 类型 | 必填/条件 | 业务说明 |
| --- | --- | --- | --- |
| `SubAccountHierarchyId` | string | 必填 | 出金源子账户 |
| `Method` | string | 必填 | `PaymentMethod` 扩展枚举 |
| `ExternalIdentifier` | string | 可选，建议传 | UW WD 单号 |
| `BankAccountId` | string | 银行出金条件 | FNZ 银行账户 ID，不能传原始银行卡号代替 |
| `Value` | Money | 直接现金出金必需 | schema 允许空，但描述明确非 disinvestment 出金要求金额 |
| `PaymentDate` | date | 可选 | 计划日期 |
| `DestinationHierarchyId` | string | 条件 | 指定子账户方式的目的账户；内部转账是否沿用此方式需确认 |
| `IsFullWithdrawal` | boolean | 可选 | 全额出金语义及是否要求关户，须按租户规则验证 |
| `Disinvestments` | InstrumentAllocation[] | 可选 | 卖出资产筹资；可能同时使用现金余额补足 |
| `Notes` | Note[] | 可选 | 业务备注 |

`Disinvestments[]` 的 `InstrumentId` 必填，`Quantity/Percentage/Value` 恰选一个，可带 `Notes/ModelPath`。不能将三个值同时提交。

HTTP 200 响应节选：

```json
{
  "PaymentId": "FNZ-PAYMENT-WD-DEMO",
  "Source": {
    "Type": "Withdrawal",
    "Id": "FNZ-WITHDRAWAL-DEMO",
    "ExternalIdentifier": "UW-WD-DEMO-001"
  },
  "Direction": "Withdrawal",
  "Value": { "Currency": "MYR", "Amount": 500.00 },
  "Status": "Authorised",
  "DateCompleted": null
}
```

### 3.3 结果与撤单

```http
GET {{FNZ_BASE_URL}}/api/gateway/openplatform/payments/{{PaymentId}}?Expand=LifecycleEvents,LinkedOrders
PUT {{FNZ_BASE_URL}}/api/gateway/openplatform/withdrawals/{{WithdrawalId}}/cancellation
```

WD cancellation 无请求体定义，成功返回 204。创建成功不代表银行收款人到账；FNZ 完成时点与银行退票/退汇处理需要书面确认。`BankAccountNotNominatedForWithdrawal`、`WithdrawalMinimumAmountNotMet`、`FullWithdrawalAlreadyExists` 等错误需明确反馈并处理预留。

### 3.4 Sell with WD

推荐初期保留 UW 的 Sell → 完成 → 激活 WD 流程，FNZ 分别创建 Sell 和 Withdrawal。若选择 FNZ `Disinvestments` 一步卖出并出金，就不能同时另发同一 Sell；需映射 FNZ 生成的关联订单并重做原有 WD 解锁逻辑。不能同时采用两种编排导致双卖、双扣。

## 4. Buy 申购

来源：[BatchOrders_Post](https://openplatform.fnz.com/Content/Flare/Redoc/#/operations/BatchOrders_Post)，schema `BatchOrderRequest` / `BatchOrder`。

### 4.1 当前链路与目标流程

UW 普通 B 主链：审批 → WF04 → 录入确认（状态不变）→ 送基金公司 WF05 → 成交/NAV 确认 WF16 → 结算 WF10。PRS/EPF 在账户、子单与现金处理上存在专门分支。

FNZ 目标流程：保留 UW 账户资格、风险/适当性、客户授权与预算检查 → FNZ 预校验/费用计算 → 创建 Buy batch → 关联每条 `OrderId` → 跟踪成交与实际结算 → 以已确认事实推进 UW 账务。

### 4.2 创建（按金额买入）

```http
POST {{FNZ_BASE_URL}}/api/gateway/openplatform/batchorders
```

```json
{
  "SubAccountHierarchyId": "000-0000000001",
  "BuyOrSell": "Buy",
  "Instruments": [
    {
      "InstrumentId": "FNZ-FUND-A-MYR",
      "Value": { "Currency": "MYR", "Amount": 1000.00 },
      "ExternalIdentifier": "UW-BUY-DEMO-001"
    }
  ],
  "ClientSettlementCurrency": "MYR",
  "IncludeChargesInAmount": true
}
```

不传 `Payment` 时按规范使用当前子账户。这里 `IncludeChargesInAmount=true` 表示本示例按含交易费用预算下单，**不是断言 UW 的 `amount` 对所有账户都应直接传 1000**；需先完成下述费用口径映射。

| 字段 | 类型 | 必填/条件 | 说明 |
| --- | --- | --- | --- |
| `SubAccountHierarchyId` | string | 必填 | 交易子账户 |
| `BuyOrSell` | enum | 必填 | Buy 使用 `Buy`；Sell 使用 `Sell` |
| `Instruments` | array | 必填 | 同一批次使用一致的数量/金额/比例分配方式 |
| `Value` | Money | 按比例买入条件 | 全批次预算，只与分配 `Percentage` 配合；逐基金 Value/Quantity 模式不传 |
| `Payment` | OrderPaymentRequest | 可选 | 外部或其他子账户供款；省略表示当前子账户 |
| `AdviceGiven` | boolean | 可选 | 是否提供投资建议，不等价于“advisor 登录” |
| `ClientSettlementCurrency` | CurrencyCode | 可选 | 客户结算币种 |
| `PricingDateTime` | date-time | 可选 | 定价时间，是否允许指定/回溯由租户控制 |
| `PriceTimeIncluded` | boolean | 可选 | 是否使用时分秒精度 |
| `IncludeChargesInAmount` | boolean | Value 订单可用 | 是否把交易费用纳入金额 |
| `CreationReason` | string | 可选 | 下单原因 |

`Instruments[]` 字段：

| 字段 | 必填/条件 | 说明 |
| --- | --- | --- |
| `InstrumentId` | 必填 | FNZ 产品 ID |
| `Value` / `Quantity` / `Percentage` | 根据所选模式 | 同一批次保持一致；百分比买入需要顶层 Value，分配合计 100 |
| `ExternalIdentifier` | 建议传 | UW 子订单/订单标识，不在 batch 顶层 |
| `Commission` | 可选 | `Percentage` 或 `Value`、`IncludeCommissionInAmount`；不是所有交易费的统称 |
| `Charges` | 可选 | `TransactionChargePercentage` 可以覆盖默认费率；不可未经映射直接灌入 UW sales charge |
| `Notes` | 可选 | OrderNote 列表 |
| `OptInDividendReinvestmentPlan` | 可选 | 股息再投资选项 |
| `NestedModelPortfolioPath` | 可选 | 模型组合路径 |

`Payment` 支持 `Method`、`PaymentSubAccountHierarchyId`、`BankAccountId`；`Method` 来自 `OrderPaymentMethod`。`ProductWrapperCash` 是文档示例值，不自动等同 UW WW 产品。

### 4.3 预校验与费用

```http
POST {{FNZ_BASE_URL}}/api/gateway/openplatform/ordersvalidationrequests
```

```json
{
  "BatchOrderInstructions": [
    {
      "ReferenceId": "UW-BUY-DEMO-001",
      "SubAccountHierarchyId": "000-0000000001",
      "BuyOrSell": "Buy",
      "Instruments": [
        {
          "InstrumentId": "FNZ-FUND-A-MYR",
          "Value": { "Currency": "MYR", "Amount": 1000.00 }
        }
      ],
      "IncludeChargesInAmount": true
    }
  ]
}
```

200 返回结果数组，逐项检查 `ReferenceId`、`IsValid`、`ValidationFlags`；HTTP 200 不能代替 `IsValid=true`。这里的 ReferenceId 只用于当次校验关联，不会保存为订单外部号。预校验不预留资金，也不能保证稍后创建成功。

```http
POST {{FNZ_BASE_URL}}/api/gateway/openplatform/batchorderrequestchargescalculation
```

费用计算使用 `BatchOrderRequest`，返回 `BatchOrderChargesCalculation.OrderLineCharges[]`。UW `salesChargeRate/salesChargeAmount/taxAmount` 与 FNZ Commission、交易费、税费是否相同需按费用条目核对。金额含费标志、MYR 本位币、实际 FX、四舍五入和最终成交费用必须一起验收。

### 4.4 创建响应与成交/结算

HTTP 200 响应节选：

```json
{
  "BatchOrderId": "FNZ-BATCH-BUY-DEMO",
  "Orders": [
    {
      "OrderId": "FNZ-ORDER-BUY-DEMO",
      "BuyOrSell": "Buy",
      "ExternalIdentifier": "UW-BUY-DEMO-001",
      "Status": "Authorised",
      "DateTimeCompleted": null
    }
  ]
}
```

```http
GET {{FNZ_BASE_URL}}/api/gateway/openplatform/batchorders/{{BatchOrderId}}
GET {{FNZ_BASE_URL}}/api/gateway/openplatform/orders/{{OrderId}}
GET {{FNZ_BASE_URL}}/api/gateway/openplatform/orderstradesexecutions?OrderIds={{OrderId}}&Expand=Trades(OrderExecutions),TradeAveragePrices,OrderExecutions
```

保存批次与每条订单的关联，不只保存第一个 OrderId。`Order.Status=Completed` 是订单生命周期终态；不能据此假设资金已经交收。根据 Trade 的实际结算信息、订单 `SettledValue` 以及现金/持仓核对结果，决定何时推进 UW WF10。

### 4.5 PRS / EPF / Wrap

UW 的 PRS/EPF 不是普通 Buy 改个标志：当前 OP 拉单有 WP7/WE 账号转换，Buy 成交有 PRS 子账户聚合，部分卖出不会直接贷记普通现金账户；Wrap 下单金额和费用输出也不同。

FNZ 通用 `BatchOrderRequest` 没有直接对应 UW `prsOrders[]` 的结构。需确认 FNZ 马来西亚 wrapper、PRS A/B 子账户、EPF 支付和赎回去向、基金资格、费用以及税务支持。在取得契约和样例前，PRS/EPF 应列为独立切换门槛，不能按普通现金 Buy 的实现估算已完成。

## 5. Sell 赎回

来源：[BatchOrders_Post](https://openplatform.fnz.com/Content/Flare/Redoc/#/operations/BatchOrders_Post)。请求结构与 Buy 共用，方向为 `Sell`。

### 5.1 业务流程

UW：资格与可售持仓检查 → 预留份额 → 审批 → WF04 → 接收确认 → WF05 → 份额/收益确认 WF16 → 结算 WF10。实际处理涉及份额扣减和现金贷记；PRS/EPF 分支不应一概进入普通现金。

FNZ：先查询并核对可售持仓 → 预校验/费用计算 → 创建 Sell → 追踪实际成交、费用和结算 → 更新 UW 持仓/现金 → 解锁可能关联的 WD。

### 5.2 按份额赎回

```http
POST {{FNZ_BASE_URL}}/api/gateway/openplatform/batchorders
```

```json
{
  "SubAccountHierarchyId": "000-0000000001",
  "BuyOrSell": "Sell",
  "Instruments": [
    {
      "InstrumentId": "FNZ-FUND-A-MYR",
      "Quantity": 100.0000,
      "ExternalIdentifier": "UW-SELL-DEMO-001"
    }
  ],
  "ClientSettlementCurrency": "MYR"
}
```

全部赎回可把该 allocation 改为：

```json
{
  "InstrumentId": "FNZ-FUND-A-MYR",
  "Percentage": 100.0,
  "ExternalIdentifier": "UW-SELL-ALL-DEMO"
}
```

百分比赎回**不传顶层 Value**时是现有持仓比例；传入顶层 Value 时含义改变为金额分配比例。UW 如仅冻结当时数量，却向 FNZ 提交全仓百分比指令，期间持仓变化可能导致超出原预留，需定义冻结和差额处理。

金额赎回使用 allocation `Value`，数量赎回使用 `Quantity`。`IncludeChargesInAmount` 只适用于 Value 模式；不能给 Quantity 模式强加含费金额语义。

### 5.3 回报、失败和现金处理

返回 `BatchOrder`（包含每条 `OrderId/Status/BuyOrSell`），查询与第 4.4 节相同。实际金额使用成交及结算数据，不能用创建时估算金额直接生成 WD。

HTTP 200 创建响应节选：

```json
{
  "BatchOrderId": "FNZ-BATCH-SELL-DEMO",
  "Orders": [
    {
      "OrderId": "FNZ-ORDER-SELL-DEMO",
      "BuyOrSell": "Sell",
      "ExternalIdentifier": "UW-SELL-DEMO-001",
      "Status": "Authorised",
      "Quantity": 100.0000,
      "DateTimeCompleted": null
    }
  ]
}
```

UW `settleSellProceeds` 处理实际份额和净额；普通非 PRS/EPF 路径会贷记现金。接入层应避免重复调用收益确认造成二次贷记。部分成交不能把整个订单直接标为拒绝并释放全部预留；需处理已成交数量、剩余冻结和后续撤单。

`InsufficientHoldings`、基金不可交易、账户暂停卖出等失败应映射为明确业务结果。撤单 API 返回 204 后仍要同步最终状态和已成交部分，不能仅凭 HTTP 成功释放全部份额。

## 6. Switch 基金转换

来源：[Switches_Post](https://openplatform.fnz.com/Content/Flare/Redoc/#/operations/Switches_Post)，schema `SwitchRequest` / `BatchOrder`。

### 6.1 业务模型

FNZ Switch 在同一 `SubAccountHierarchyId` 内卖出一组基金，再按比例买入另一组基金；可涉及多条外部订单。UW 当前 SW 为主订单加 SS（转出）/SB（转入）子腿，腿状态和主单状态分开维护。

不要把 Switch 简化成“立即 Sell，再独立 Buy”：这样会丢失转换费用、依赖关系、同基金公司/跨基金公司限制及异常处理。应优先验证 FNZ 原生 Switch 能否覆盖 UW INTRA/INTER；不支持的情况另行定业务方案。

### 6.2 创建与费用计算

```http
POST {{FNZ_BASE_URL}}/api/gateway/openplatform/switchrequestchargescalculation
POST {{FNZ_BASE_URL}}/api/gateway/openplatform/switches
```

两个接口都使用 `SwitchRequest`；费用接口返回 `BuyOrderLineCharges[]` 与 `SellOrderLineCharges[]`，不创建交易。

```json
{
  "SubAccountHierarchyId": "000-0000000001",
  "Sells": [
    { "InstrumentId": "FNZ-FUND-A-MYR", "Quantity": 100.0000 }
  ],
  "Buys": [
    { "InstrumentId": "FNZ-FUND-B-MYR", "Percentage": 60.0 },
    { "InstrumentId": "FNZ-FUND-C-MYR", "Percentage": 40.0 }
  ],
  "ClientSettlementCurrency": "MYR",
  "CreationReason": "UW-SW-DEMO-001"
}
```

`CreationReason` 只是原因文字，不是官方订单外部键，不能拿它代替持久化映射和 request ID。

| 字段 | 类型 | 必填/条件 | 说明 |
| --- | --- | --- | --- |
| `SubAccountHierarchyId` | string | 必填 | 本次转换账户 |
| `Sells` | array | 必填 | 转出 allocation |
| `Sells[].InstrumentId` | string | 必填 | 转出基金 |
| `Sells[].Quantity/Percentage/Value` | decimal/Money | 按模式 | 份额、持仓比例或金额；接入层选择一种并统一同组模式 |
| `Sells[].Charges` | object | 可选 | `TransactionChargePercentage` |
| `Buys` | array | 必填 | 转入 allocation |
| `Buys[].InstrumentId` | string | 必填 | 转入基金 |
| `Buys[].Percentage` | decimal | 必填 | 对转换所得的投资比例；正常全分配方案合计 100 |
| `Buys[].Priority` | integer | 可选 | 数字较小者更优先释放买单 |
| `Buys[].OptInDividendReinvestmentPlan` | boolean | 可选 | 分红再投资 |
| `Buys[].Charges` | object | 可选 | `TransactionChargePercentage` |
| `AdviceGiven` | boolean | 可选 | 是否提供投资建议 |
| `ClientSettlementCurrency` | CurrencyCode | 可选 | 结算币种 |
| `CreationReason` | string | 可选 | 原因 |
| `AdditionalCashForBuys` | Money | 可选 | 买入追加现金 |
| `CashToKeepFromSell` | Money | 可选 | 卖出后保留现金；与比例、费用共同验证 |

FNZ 请求没有 UW 的 `switchType=1/2`、`sellDetail/buyDetail` 字符串，也没有 Switch 顶层或 allocation 的 `ExternalIdentifier`。不可添加 schema 不接受的字段。INTRA/INTER 的识别及计费需要租户配置或补充约定。

### 6.3 响应与逐腿关联

HTTP 200 响应节选：

```json
{
  "BatchOrderId": "FNZ-BATCH-SW-DEMO",
  "Orders": [
    { "OrderId": "FNZ-SW-SELL-1", "BuyOrSell": "Sell", "Instrument": { "InstrumentId": "FNZ-FUND-A-MYR" }, "Status": "Authorised" },
    { "OrderId": "FNZ-SW-BUY-1", "BuyOrSell": "Buy", "Instrument": { "InstrumentId": "FNZ-FUND-B-MYR" }, "Status": "Authorised" },
    { "OrderId": "FNZ-SW-BUY-2", "BuyOrSell": "Buy", "Instrument": { "InstrumentId": "FNZ-FUND-C-MYR" }, "Status": "Authorised" }
  ]
}
```

还应处理规范的 `SwitchBatchOrderIds[]`，不能假设永远只有一批次。按返回 ID、方向、基金、请求 allocation 建立子腿关联；不依赖数组顺序。相同基金重复腿、合并/拆分订单的映射策略须确认；不能仅按 InstrumentId 覆盖已有映射。

### 6.4 UW 当前腿状态与 FNZ 同步建议

| UW 对象 | 当前 OP 链路 | 接 FNZ 的处理 |
| --- | --- | --- |
| 主单 | 审批后 WF06；所有腿 WF10 后主单完成 | 主单完成必须由全部必要腿及资金结算事实决定 |
| 转出 SS 腿 | WF06 → `UPDATE_WORKFLOW` WF07 → `SW_ORDER_UNIT_CONFIRM` WF17 → WF10 | 对应卖出送单、实际成交、实际结算；不能以创建 batch 代替全部阶段 |
| 转入 SB 腿 | WF08 → `UPDATE_WORKFLOW` WF09 → `SW_AMOUNT_CONFIRM` WF18 → WF10 | 对应买入释放、实际金额/份额、实际结算 |

当前 `confirmSwitchLeg` 在 WF17/WF18 处理持仓并写历史，主单当前 workflow 保持；`completeProcessedLeg` 要求腿已处理且全腿已更新，不能跳过必要成交数据直接完成。这使 FNZ 分腿先后结算、部分成交、转出成功但转入失败成为必须专门设计的差异。

外部资金或持仓已发生变化后，不得简单撤销整笔 Switch 或重新发起整组交易。保留已成交腿，暂停未完成腿/主单，按租户支持的撤单、补单或人工补偿处理，并核对现金残值。

## 7. 查询、撤单、错误与恢复

### 7.1 查询接口目录

以下路径均相对于 `/api/gateway/openplatform`，已在本次 OpenAPI 核对。

| Method / Path | 用途及关键参数 |
| --- | --- |
| `GET /enums` | `EnumNames` 必填；查询扩展枚举 |
| `GET /cashbalances` | `HierarchyId` 必填；可带 `AsAt/Currency/DaysOfSettlementOffsetForTrading` |
| `GET /holdings` | 按 `HierarchyId/HierarchyIds` 查询；`IncludeAvailable`、`IncludeCashBalance` 等按需传 |
| `GET /payments/{paymentId}` | 支付查询；`Expand=LifecycleEvents,LinkedOrders` |
| `GET /pendingpaymentspaginatedsearch` | 待处理支付；账户、方向、状态、创建日期、分页等过滤 |
| `GET /completedpaymentspaginatedsearch` | 完成支付；与 pending 合用，避免订单转终态后从同步窗口丢失 |
| `GET /batchorders/{batchOrderId}` | 批次与子订单 |
| `GET /orders/{orderId}` | 完整订单状态、允许动作、累计成交/结算信息 |
| `GET /orderspaginatedsearch` | 按账户、状态、创建/完成/拒绝日期、OrderIds、方向等查询 |
| `GET /orderstradesexecutions` | `OrderIds/TradeIds` 至少一组；按 Expand 请求成交与执行明细 |
| `GET /orders/{orderId}/audit` | 订单审计信息；可辅助异常核对 |

订单与支付分页使用 `Start/Count`，概览示例 `Start=1`，下一页为 `Start+Count`；结果为 `PageOfResults/TotalNumberOfResults`。这与 OP `page/totalCount` 不同。同步需保存游标、重叠时间窗口并去重；已知未终态 ID 必须持续跟踪，不能只扫当日创建记录。

### 7.2 关键结果字段

| 资源 | 字段 | 处理意义 |
| --- | --- | --- |
| Payment | `PaymentId/Source/Direction/Value/Status` | 支付身份、关联来源、方向和当前结果 |
| Payment | `DateCompleted/DatePosted/LifecycleEvents/Actions` | 完成/记账时点、历史与可操作性；可空和 Expand 行为需处理 |
| Order | `OrderId/Status/ExternalIdentifier/Actions/Rejection` | 订单关联、可撤销性、拒绝原因 |
| Order | `TotalValue/ChargesValue/OrderValue` | 客户支付/收取的总额、费用和不含费订单额；不能机械套同一加减公式到 Buy/Sell |
| Order | `FilledQuantity/FilledValue/SettledValue` | 区分委托、成交与结算 |
| Trade | `TradeId/Quantity/FxRate/SettlementValue` | 成交级关联与金额 |
| Trade | `SettlementDate` | 计划结算日期，不能单独证明已结算 |
| Trade | `ActualSettlementDateTime/ReversedDateTime` | 实际结算/冲正证据；可能为空或后续变化 |
| Execution | `ExecutionId/Quantity/Price/TradeDateTime` | 去重、部分成交及多次成交聚合 |

成交查询返回数组。下面是单笔 Sell 已实际结算的**合成响应节选**，用于说明层次和关联，不作为真实定价/费用样例：

```json
[
  {
    "OrderId": "FNZ-ORDER-SELL-DEMO",
    "Trades": [
      {
        "TradeId": "FNZ-TRADE-DEMO",
        "BuySellShortSell": "Sell",
        "Quantity": 100.0000,
        "MarketCurrency": "MYR",
        "SettlementCurrency": "MYR",
        "SettlementDate": "2026-11-13",
        "ActualSettlementDateTime": "2026-11-13T10:00:00+08:00",
        "ReversedDateTime": null,
        "SettlementValue": { "Currency": "MYR", "Amount": 200.00 },
        "OrderExecutions": [
          {
            "ExecutionId": "FNZ-EXECUTION-DEMO",
            "TradeDateTime": "2026-11-12T10:00:00+08:00",
            "Quantity": 100.0000,
            "Price": { "Currency": "MYR", "Amount": 2.00 }
          }
        ]
      }
    ]
  }
]
```

同一 Execution 可能在顶层 `OrderExecutions` 和 `Trades[].OrderExecutions` 同时出现，不能把两处数据相加。部分结算需要逐 Trade 判断并聚合，某一条 Trade 的实际结算时间有值不代表整笔订单已全部结算。

### 7.3 撤单

| 场景 | 接口 | 请求及响应 |
| --- | --- | --- |
| DP | `PUT /deposits/{depositId}/cancellation` | 可传 `CancellationReason`；204 |
| WD | `PUT /withdrawals/{withdrawalId}/cancellation` | 未定义 body；204 |
| B/S 单订单 | `PUT /orders/{id}/cancellation` | `OrderType=Order`、可选 `CancellationReason`（最长 50）；204 |
| Batch | 同一 cancellation 操作 | schema 包含 `OrderType=BatchOrder`；目标 ID 和允许状态按租户验证 |
| Switch | 本次未发现独立 Switch cancellation 操作 | 是否允许按批次撤销及如何处理已成交腿，必须单独确认 |

不能把 `PaymentId` 默认用作 depositId/withdrawalId；使用支付 `Source` 及租户约定解析对应来源资源。撤销可能尚在等待成交对手方确认（如 `PendingCancel`）；UW 应等待最终结果再释放剩余预留。

### 7.4 错误契约

合成错误示例：

```json
{
  "Errors": [ { "Code": "InsufficientCash", "Message": "Insufficient cash for this request" } ],
  "TraceId": "FNZ-TRACE-DEMO",
  "Type": "/errors/platform-validation-error",
  "Title": "Failed platform validation",
  "StatusCode": 422
}
```

| 结果 | 建议处理 |
| --- | --- |
| 200 创建成功 | 保存资源和关联；继续跟踪，不直接完成交易 |
| 200 预校验 `IsValid=false` | 当业务校验失败处理，逐项读取 ValidationFlags |
| 204 撤单成功响应 | 继续核对终态、成交和剩余预留 |
| 400 | schema/类型/必填问题，修复映射，不能原样无限重试 |
| 401/403 | 按实际部署鉴权错误处理，修复 token/scope/账户权限；不能解释为订单拒绝 |
| 422 | 业务约束；保存 Errors、TraceId，按错误码归一化 |
| 500/503、超时、连接断开 | 结果可能未知，按第 1.3 节恢复；不能直接新建另一笔 |
| 部分返回或关联数据为空 | 进入待补全，记录原报文，禁止编造 NAV/到账金额/日期 |

API 校验失败、平台订单拒绝、市场撤单、资金冲正是不同事件。`Rejected/Failed` 也要先判断是否存在已成交/已记账部分，不能无条件释放所有资产。

## 8. UW 与 FNZ 状态映射

**下表是接入建议，不是 FNZ 官方提供的 UW 映射，也尚未实现。** UW 内部审批状态继续由 UW 管理；FNZ 状态按资源类型保存原值，不能只存一个中文标签。

| FNZ 资源/事实 | 语义 | UW 建议动作与限制 |
| --- | --- | --- |
| 创建响应及 `Created/Confirmed/Authorised` | 创建、提交或校验完成 | 保存受理结果；不等同 UW 客户审批，也不等同成交/结算 |
| Order `Pooled` | 基金订单已汇集，未送对手方 | 保持外部处理中；不按已送基金公司处理 |
| Order `Placed` | 已送市场 | 有匹配订单和受理记录后，可驱动 B/S WF04→WF05；SW 逐腿映射到 WF07/WF09 |
| Order `Placing/PendingAmendment` | 发送/修改处理中 | 保存原状态，不伪造确认 |
| Order `PartFilled` 或多条 Execution | 部分成交/多次执行 | 聚合实际成交，维护剩余冻结；当前单次确认模型需扩展 |
| 成交数据齐全，未实际结算 | NAV、数量、费用已确认 | B/S 对应 WF16，SW 对应 WF17/WF18 的业务阶段；需确认当前提前记账与 FNZ 台账差异 |
| Order `Completed` | 订单终态 | 结合 Trade 实际结算、SettledValue 和对账才能判 UW WF10；不要仅凭此字符串完成 |
| Payment `Completed` | 支付终态 | DP/WD 核对实际入/出金后推进 WF10，确保同一支付只记账一次 |
| `PendingCancel` | 撤单未最终确认 | 保留未决状态与预留 |
| Order `Cancelled/Rejected/Failed/Expired` | 不同类型外部终态 | 按类型及已成交部分决定 UW 取消/拒绝和剩余释放，保留原因 |
| Payment `Cancelled/Deleted` | 支付取消/删除 | 不自动等同订单拒绝；确认未到账/未出账，再取消或补偿 |
| Trade `ReversedDateTime` 有值 | 已有成交被冲正 | 独立冲正链路及对账；不能再次套用正常成功事件 |
| 未知扩展状态 | 租户新增或未覆盖 | 保存原值、告警和待处理，禁止默认归为完成 |

FNZ OrderStatus 文档列出 14 种值，PaymentStatus 列出 7 种值，且均可扩展。UW WF01/02/03/23/24/27/29 等本地审批、收据和组合等待状态没有一一对应的 FNZ 状态，必须保留两个维度。

### 8.1 如何与我们现有 workflow 对应

采用“**保留 UW 业务 workflow + 保存 FNZ 原始状态 + 根据业务事实触发 UW 动作**”的方式。不是将 `Authorised` 改名为 WF04，也不是让 FNZ 给 UW 发送 `UPDATE_WORKFLOW`。

| 维度 | 谁决定 | 负责内容 |
| --- | --- | --- |
| UW workflow | UW 业务服务/状态机 | 客户和主管审批、收据、组合等待、待成交确认、完成/拒绝/取消 |
| FNZ resource status | FNZ | Payment、Order 等资源的原始执行状态；逐资源保存，不压成一个主单状态 |
| 同步处理进度 | FNZ 适配程序（待开发） | 尚未发送、发送结果未知、已关联、待补数据、待撤单、待对账、异常待处理 |
| 账务处理进度 | UW 账务处理及对账 | 哪条成交/支付已记账、剩余预留、已结算金额/份额、冲正记录 |

后两个维度是建议增加的处理记录，不是现有 `WorkflowCodeEnum` 值。`WF04/WF16` 等为本文简写，落库仍使用完整 `WF00000004/WF00000016`。同一 UW workflow 下可以存在多个 FNZ 状态，例如 WF04 下外部订单可能是 Authorised、Pooled 或 Placing。

```mermaid
flowchart LR
    A[UW 审批或资料完成] --> B[待发送任务及固定 requestId]
    B --> C[创建 FNZ 资源并保存关联]
    C --> D[查询原始状态及成交结算明细]
    D --> E[关联校验 去重 业务条件判断]
    E --> F[UW 领域动作与 workflow]
    E --> G[待补全或异常处理]
    F --> H[账务及关联订单事件]
```

FNZ 的查询返回“当前快照”，不保证 UW 每次都能看到中间状态。未来若启用推送，也必须经过同一条件判断，不能让查询和推送分别执行一遍记账。

### 8.2 公共触发条件（后续五张表共用）

下列 G0～G5 是**本设计的业务判断名称**，不是 FNZ 字段，也不是当前 UW 已实现的方法。

| 条件 | 必须满足的事实 | 不满足时 |
| --- | --- | --- |
| G0：身份与权限一致 | 已通过 UW 必要审批；provider=FNZ；UW 主/子单、FNZ 资源 ID、子账户、方向、基金、币种关联一致；请求版本明确 | 不推进 workflow，不记账；隔离异常 |
| G1：外部受理已确认 | 创建结果含可核验的资源 ID，或超时后通过查询恢复；关联已持久化 | 超时保持“结果未知”，不能当拒绝或再生成新单 |
| G2：全量成交数据可确认 | 所有必要子订单/PRS 子账户的实际成交已完整取得；无未决剩余委托；份额、价格、金额、费用、币种、FX 可核对；Execution/Trade 去重 | 只有部分成交则记录明细与剩余预留，不调用当前整单确认方法 |
| G3：整单实际结算可确认 | G2；所有应结算且未被冲正的 Trade 有实际结算证据；结算金额/份额、费用、现金和持仓已核对，且没有待处理更正/差额 | 保持待结算/异常；计划 SettlementDate 或单条 Trade 已结算不足以通过 |
| G4：支付完成可确认 | Payment 为 Completed；来源、方向、币种和实际金额/费用已核实；满足租户约定的银行处理完成边界；未重复入/出账 | 不完成 DP/WD，不放开相关余额或下游订单 |
| G5：终止剩余部分可确认 | 取消/拒绝/失败为确定业务结果；已成交、已支付、已结算及剩余冻结都已辨明 | 保持待撤单/异常；不释放全部资产 |

G2 不要求“实际成交金额一定等于原预算”：金额单、费用和价格变化可能导致差异，应按交易模式及租户确认的容差核对。`PartFilled` 是一种明确的部分成交状态（文档主要用于交易所订单）；即使未返回该状态，也要按成交明细识别部分执行。

G3 优先使用 `Trade.ActualSettlementDateTime`、实际结算值及对账；若租户某类基金不填该字段，必须取得其替代结算证据契约后再实现，不能把空值解释为已结算。冲正需要独立处理，不能仅过滤被冲正的 Trade 后把净差额忽略。

这里的对账分为入账前校验外部结算结果与 UW 预期变更、入账后核对处理结果。不能要求“尚未入账的 UW 余额已经等于 FNZ 新余额”才允许处理；也不能在入账或入账后校验失败时把整单标为 WF10。

### 8.3 DP：入金 workflow 对照

普通线下入金主链为 `WF23（需要收据时）→ WF03 → WF10`；FPX 主链为 `WF24 → WF21 → WF10`。它们不是 Buy/Sell 的 WF04→WF05→WF16 链路。

| UW 当前阶段/目标 | FNZ 状态或事实 | 触发条件 | UW 动作及改造要求 |
| --- | --- | --- | --- |
| WF23 等待收据 → WF03 | 无直接对应状态 | UW 收据上传并满足资料规则 | 继续使用 `RECEIPT_UPLOADED`；不因 FNZ Authorised 跳过收据 |
| WF03 待付款，首次发送 | 尚无 Payment | G0；线下资料和支付方式满足要求，尚未发送 | 创建 Deposit，持久化 requestId；业务状态保持 WF03 |
| WF03 保持 | Payment Created/Confirmed/Authorised/Placed | G1；未满足 G4 | 只保存 PaymentId、Source.Id、原状态和阶段日期；不贷记现金 |
| WF03 → WF10 | Payment Completed | G0 + G4 | 先核对实际净额与费用，执行一次现金贷记和完成事件；之后才触发关联 Buy |
| 历史 WF04 DP | 不能直接对应某个 FNZ 状态 | 确认历史订单来源与是否已入账 | 先走受控兼容/迁移规则；统一 OP handler 对 DP 录入要求 WF03，不能直接把旧 WF04 送入正常完成逻辑 |
| WF24 → WF21 | 外部支付网关成功，未必是 FNZ Payment 完成 | 确认实际网关回调及唯一支付关联 | 保留 `FPX_CALLBACK_SUCCESS`；FNZ Authorised/Placed 不能冒充网关成功 |
| WF21 → WF10 | FPX 清算及 FNZ 侧对账事实（是否有 FNZ Payment 取决于最终方案） | 确定唯一资金入账责任主体并核对到账 | 接通 `FPX_SETTLEMENT_COMPLETE` 对应业务服务；禁止网关和 FNZ 各贷记一次 |
| WF03 → WF15（确定失败） | 无统一 Payment Rejected 枚举；可能是已确认业务失败 | G5，确认未到账；不能仅凭 HTTP 失败 | 当前存在 `OP_COMPLETE(success=false)` 到管理员拒绝；FNZ 需显式业务失败分类 |
| 未完成 → WF20（取消目标） | Payment Cancelled，或 Deleted 且业务确认为取消 | G5、取消原因明确、未入账 | 当前 DP WF03/WF21 不能直接套用已有早期 CLIENT_CANCEL 路径；需补相应外部取消动作/状态转换及关联 Buy 终止 |
| 已 WF10 后银行退回/冲正 | 已记账事实发生反向更正 | 有唯一反向业务证据 | 走冲正/补偿并重算受影响资金，不把完成订单直接改为 WF15/20 |

对应当前实现：`DepositWorkflowConfig`、`DepositOrderServiceImpl`、`TrnOrderOpServiceImpl.handleCompleteDepositExecution`、`BuyWithDepositLifecycleListener`。最后一个监听器依赖 UW 的完成事件，因此只更新数据库 workflow 字段会漏掉关联申购解锁。

### 8.4 WD：出金 workflow 对照

普通出金为 `WF01 或 WF02 → WF04 → WF10`；组合 Sell with WD 从 `WF29` 等待卖出完成后进入 WF04。当前统一 OP 接收确认对 WD 只写接收标记，不推进 WF05；状态机里存在旧 OP_ENTRY→WF05 分支，两者不能混淆。

| UW 当前阶段/目标 | FNZ 状态或事实 | 触发条件 | UW 动作及改造要求 |
| --- | --- | --- | --- |
| WF01/02 → WF04 | 无直接对应状态 | UW 主管/客户审批通过 | 保留原审批与现金预留规则；审批前不向 FNZ 发送可执行出金 |
| WF29 → WF04 | 关联 Sell 已按 UW 完成规则结束 | Sell 的 G3 通过，实际可出金净额及来源已确定 | 经 `SELL_COMPLETED` 激活 WD；按实际净额预留，不能用估算卖出金额 |
| WF29 → WF26 | 关联 Sell 确定失败且没有可用于该 WD 的完成资金 | 组合业务失败条件满足 | 走 `SELL_FAILED`/组合终止，不创建 FNZ Withdrawal |
| WF04 首次发送 | 尚无 Payment | G0；可出金余额、银行 nominated 权限、预留有效 | 创建 Withdrawal，记录资源与请求 |
| WF04 保持 | Payment Created/Confirmed/Authorised/Placed | G1，未满足 G4 | 保存原状态，保留预留；不因 Placed 自动变 WF05，除非另行明确业务含义 |
| WF04 → WF10；旧 WF05 兼容完成 | Payment Completed | G0 + G4，核对收款银行和实际金额 | 执行一次 `settleReserved`，再发 `WITHDRAW_SETTLE`；完成组合关系 |
| WF04/旧 WF05 → WF15 | 确定拒绝/失败 | G5，未发生已支付部分 | 执行剩余预留释放和拒绝；不能用网络超时触发 |
| WF04/旧 WF05 → WF20 | Payment Cancelled；Deleted 需先分类 | G5；外部终态及剩余冻结已核对 | 增加 provider-aware 撤销门禁，不能沿用“本地点击取消立即释放”假设 |
| 已 WF10 后退汇 | 原支付已经完成，出现退回事实 | 银行/FNZ 退汇契约及反向金额明确 | 独立退款/补偿；不重复执行原 WD 的释放或扣款 |

对应当前实现：`WithdrawalWorkflowConfig`、`WithdrawalServiceImpl`、`TrnOrderOpServiceImpl.handleWithdrawalExecution`、`SellWithWithdrawalLifecycleListener`。若使用 FNZ Disinvestments，必须关闭同一组合的 UW 独立 Sell 发送，重新建立 LinkedOrders 关联，不能两条链同时执行。

### 8.5 Buy：申购 workflow 对照

主链：`WF02 → WF04 → WF05 → WF16 → WF10`。Buy with DP 先在 WF27 等待到账，再按原授权规则进入 WF02 或 WF04。下表是**完成第 9.3 节账务解耦后的 FNZ 目标行为**，不能直接调用现有 OP 方法而假定只变状态。

| UW 当前阶段/目标 | FNZ 状态或事实 | 触发条件 | UW 动作及改造要求 |
| --- | --- | --- | --- |
| WF27 → WF02/04 | 关联 DP 满足 G4 | 实际到账、分配和预留完成；是否免再次确认沿用 UW 已有授权规则 | `DEPOSIT_COMPLETED` 解锁；FNZ 自动 Investments 和 UW 独立 Buy 必须二选一 |
| WF02 → WF04 | 无直接对应状态 | UW 客户审批完成 | 保留 `CLIENT_APPROVE`、预算和资格校验 |
| WF04 保持并标记受理 | Order Created/Confirmed/Authorised | G0 + G1 | 绑定 batch/order ID，记录受理；不调用成交确认 |
| WF04 保持 | Order Pooled/Placing | 已关联，尚无可靠送市场证据 | 记录外部进度；Pooled 明确不代表已送对手方 |
| WF04 → WF05 | Order Placed，或可验证的历史送单事实 | G0 + G1，且已确认该订单送市场 | 复用业务上的送单转换；当前事件为 `BOOKING_TO_FUND_HOUSE`，FNZ 关联校验替代 OP 专有号校验 |
| WF05 保持，记录部分成交 | PartFilled 或部分 Execution/Trade | 仅部分执行，G2 尚不成立 | 保存成交明细和剩余预留，不能将每个 fill 当作整单 `confirmBuyExecution` |
| WF05 → WF16 | 不要求某一个 FNZ 状态名称；实际完整成交数据可确认 | G2；价格、数量、费用和本金口径齐全 | 记录成交确认及待结算信息；FNZ 路径暂不生成可重复使用的已结算资产 |
| WF16 → WF10 | 整单实际结算事实 | G3；所有必要子单完成且账务核对通过 | 按未处理结算明细结算预留、确认持仓/成本、完成订单；保证与成交记录不双记 |
| WF04/05 → WF15 | Rejected/Failed/Expired，且明确未成交 | G5，原因分类为业务失败 | 释放未使用资金并拒绝；Expired 的业务分类须明确，不能机械等同管理员拒绝 |
| 未完成 → WF20 | Cancelled | G5；只取消未成交剩余部分 | 已成交部分保留并跟踪结算；部分取消不能调用整单释放 |
| 已 WF16/10 后变更/冲正 | Trade 更正或 ReversedDateTime | 有可关联原记账的变更事实 | 单独补差/冲正，不重跑普通成功/拒绝事件 |

**当前行为差异必须改：** `confirmNormalBuyExecution` 在 WF05 时已调用 `settleReserved` 和 `creditBuyUnit`，然后推进 WF16；`handleSuccessfulExecution` 的 B 分支在最终完成时跳过重复结算。因此仅新增 FNZ 状态映射会保留提前记账时点。建议 FNZ 路径把成交记录与实际结算记账分开，OP 路径保持原有行为。

PRS 还需注意：当前 `confirmPrsBuyExecution` 第一条子账户确认即可使主单进入 WF16，后续子账户继续处理。FNZ 的“全部成交/结算完成”判断必须检查所有必要子账户，不能看到主单 WF16 就认为 A/B 都已齐全。EPF/Wrap 的本金、费用和资金来源分支继续保留。

### 8.6 Sell：赎回 workflow 对照

主链与 Buy 的状态编号相似，但资金方向及副作用相反。FNZ 路径应以实际可结算净额决定可用现金和关联 WD，而不是把委托净值作为最终到账金额。

| UW 当前阶段/目标 | FNZ 状态或事实 | 触发条件 | UW 动作及改造要求 |
| --- | --- | --- | --- |
| WF02 → WF04 | 无直接对应状态 | UW 审批、可售持仓及份额预留有效 | 保留原审批与预留 |
| WF04 保持并标记受理 | Order Created/Confirmed/Authorised | G0 + G1 | 保存外部关联，不扣减整笔持仓 |
| WF04 保持 | Pooled/Placing | 尚无可靠送单证据 | 仅更新外部处理进度 |
| WF04 → WF05 | Placed 或可验证的送单历史 | 已受理、方向/基金和对应订单一致 | 触发送单阶段转换 |
| WF05 保持，记录部分成交 | PartFilled 或部分 Execution/Trade | G2 未满足 | 记录实际已售数量、未决数量和预留；已结算部分按独立明细处理，不误标整单完成 |
| WF05 → WF16 | 完整成交及收益数据 | G2；实际数量、毛额、净额、费用、FX 已核对 | 记录待结算收益，不无条件生成可出金现金 |
| WF16 → WF10 | 全部实际结算事实 | G3 | 扣减/结算对应份额，普通现金路径贷记实际净额；PRS/EPF 依实际去向处理；之后发布完成事件解锁 WD |
| WF04/05 → WF15 | 确定未成交的 Rejected/Failed 等 | G5 | 释放尚未使用份额，并终止不再可执行的关联 WD |
| 未完成 → WF20 | Cancelled | G5 | 只释放剩余份额；已成交或部分结算部分继续保留并核对 |
| 已执行后的冲正 | ReversedDateTime 或已确认更正 | 原成交、原持仓/现金记账能够关联 | 反向修正持仓和现金，并评估已激活 WD，不能只改主单状态 |

**当前行为差异必须改：** `OrderUnitConfirmHandler` 调用的是 `confirmSellProceeds`；它在推进 WF16 前执行 `settleSellProceeds`，包含份额结算及普通现金贷记。最终 `settleSellExecution` 会检查收益是否已经确认，避免重复。FNZ 若在成交阶段就直接复用该方法，会把“待结算收益”按现有口径入账，需要为 FNZ 分开记录成交与可用资金形成。

### 8.7 Switch：主单与两类腿分别对应

Switch 主单不能随某一条 FNZ Order 的状态一起变化。当前 UW 主单审批后为 WF06；转出腿 SS 从 WF06 开始，转入腿 SB 从 WF08 开始。主单在所有必要腿完成后才变 WF10。

| UW 对象/转换 | FNZ 状态或事实 | 触发条件 | UW 动作及改造要求 |
| --- | --- | --- | --- |
| 主单 WF02 → WF06 | 无直接对应状态 | UW 审批通过，转出持仓预留及转换校验满足 | 保留原主/腿创建和审批逻辑，发送一次 Switch |
| 主单保持 WF06；SS 保持 WF06；SB 保持 WF08 | Switch 创建返回 BatchOrder 与子订单 | G0 + G1 | 保存所有 batch/order 与 SS/SB 关联，不依赖数组顺序，不假造腿的 ExternalIdentifier |
| SS WF06 → WF07 | 对应 Sell Order Placed 或可靠历史 | 对应腿送单事实明确 | 更新这一条 SS 腿，不把整组所有腿同时推到确认中 |
| SB WF08 → WF09 | 对应 Buy Order 已释放并 Placed 或可靠历史 | FNZ 已实际生成/释放该 Buy，关联完整 | 更新这一条 SB 腿；Sell 完成不能单独证明 Buy 已送单 |
| SS/SB 部分成交 | 对应腿的部分执行数据 | 该腿 G2 未满足 | 记录腿内多次成交；维持待确认 workflow 和剩余预留 |
| SS WF07 → WF17 | 该腿完整卖出成交 | 该腿 G2 | 记录实际转出金额/份额及待结算信息；FNZ 路径不能无条件直接整腿记账 |
| SB WF09 → WF18 | 该腿完整买入成交 | 该腿 G2 | 记录转入金额、份额、价格与成本；不得使用预估分配额替代实际值 |
| SS WF17 → WF10 | 该腿实际结算 | 该腿 G3，资金去向和转换中间余额可核对 | 确认转出腿结算；不自动贷记为客户可提现现金 |
| SB WF18 → WF10 | 该腿实际结算 | 该腿 G3 | 确认转入份额/成本；防止成交阶段与结算阶段重复增加 |
| 主单 WF06 等处理中 → WF10 | 全部必要腿已完成 | 全腿关联完整、各腿 G3、费用/追加现金/保留现金与差额均核对完毕 | 主单汇总完成，发布一次完成事件；不能只检查第一个 batch |
| 某腿拒绝/失败/撤销 | 对应 Order 终态 | G5，并检查其他腿是否已执行 | 处理剩余腿和冻结；有成功腿时进入异常协调，不简单整组拒绝并释放全部持仓 |

当前代码有两个特别需要处理的约束：

1. `confirmSwitchLeg` → `applyExecution` 在 WF17/WF18 已扣/加持仓，`completeProcessedLeg` 主要标记完成；FNZ 路径需把成交与实际结算的账务职责明确拆开。
2. `completeProcessedLeg` 调用 `requireAllLegsUpdated`：转出腿至少到 WF07、转入腿至少到 WF09（或后续状态）才允许完成。这**不是要求所有腿都已成交**，但 FNZ 若先结算卖出、随后才释放买入，仍可能被此门禁阻挡。建议 FNZ 允许记录单腿真实结算，主单再按全腿汇总；OP 原规则保留。

当前 `applyExecution` 的普通 Switch 处理以持仓出入为主，没有因转出就自动给客户普通现金账户贷记。若 FNZ 报告转换中间现金，必须区分受限中间资金与客户可用现金，避免产生额外 WD 能力。

### 8.8 状态跳跃、乱序、部分成交如何落到 UW

| 实际情况 | 处理顺序 | 禁止的处理 |
| --- | --- | --- |
| 首次查询就 Order Completed，UW 还在 WF04 | 补查该订单的 Trade/Execution/结算证据 → 校验 G0～G3 → 通过受控恢复动作完成缺失的业务处理 → 每个副作用只执行一次 | 为了凑 WF04→05→16→10，伪造 FNZ 发送过的回调或真实阶段时间 |
| FNZ 最新快照缺少 Placed 历史，但有真实成交 | 记录“由成交事实确认已执行”，使用带证据的内部恢复转换；外部送单时间未知就保留未知 | 把本地同步时间写成 FNZ 实际送单时间 |
| 仅 Completed，取不到成交/结算明细 | 保存原状态，处理进度置待补全；继续查询或人工核对 | 用当前 NAV、订单预算或计划 SettlementDate 补造实际成交/结算 |
| 已处理成交后收到旧 Authorised 快照 | 保存审计，按资源事实及已处理标记拒绝业务回退 | 依据状态字符串排序覆盖当前 workflow |
| 同一成交从顶层和 Trades 子层重复出现 | 按同一外部成交身份只记一次；更正则按版本/原值差额单独处理 | 累加两层 OrderExecutions 或每次全量查询都再次入账 |
| 部分成交后取消剩余委托 | 对已成交/已结算部分保留原事实；确认剩余撤销后释放剩余；记录“部分执行后取消”的组合结果 | 整单 WF20 后全额释放；或 WF10 隐藏未执行部分 |
| 处理时崩溃、事件重复到达 | 持久化接收记录；在账户/订单锁及数据库事务下检查已处理明细；业务变更与处理标记保持一致，失败可重试 | 只靠内存去重，或先标成功再执行账务 |
| 已完成后发现 ReversedDateTime | 关联原 Trade 与记账，启动反向账务及下游检查 | 忽略已终态订单的后续变化，或重新跑普通创建/成功流程 |

“部分执行后取消/失败”的完整业务结果当前单个 workflow 枚举表达不足。建议用外部明细和处理结果维度先保留事实；是否增加专门业务状态由业务确认。在规则落地前进入异常处理，不能默认自动终结。待完成 ID 轮询之外，还需要终态重查窗口/对账补漏，才能发现事后冲正。

`OrderWorkflowEngine.fire` 会保存 workflow 历史并发布 `OrderTransitionedEvent`。所有恢复动作都必须保留这些行为及幂等，不允许直接 SQL 修改 `trn_order.workflow_code` 来跳过业务处理。

### 8.9 一个 Buy 实例：我们应该如何接收 FNZ 进展

以客户已批准、预算 1,000 MYR 的普通现金 Buy 为例，金额及费用以真实回报为准：

| 步骤 | 外部结果 | UW workflow | UW 应发生的动作（FNZ 目标设计） |
| --- | --- | --- | --- |
| 1 | 尚未发送 | WF04 | 资金已按 UW 规则预留；写发送任务 |
| 2 | 创建返回 BatchOrderId、OrderId，Authorised | WF04 | 保存关联与受理，不记最终持仓 |
| 3 | 查询返回 Placed | WF05 | 记录送单事实 |
| 4 | 完整成交数据到达，实际结算时间尚空 | WF16 | 保存实际份额/成本/费用与未结算信息；不能将持仓或收益误作已结算可用资产 |
| 5 | 所有必要 Trade 实际结算，账务核对通过 | WF10 | 按明细完成资金结算、持仓确认；剩余预留按实际差额处理；发布一次完成事件 |
| 6 | 重复查询仍是相同成交/结算 | WF10 | 更新同步审计即可，不再次扣现金或加份额 |

若首次查询直接看到第 5 步，仍须取得步骤 4 的实际数据才能完成；实现内部恢复时要记录“本次查询补全”，而不是伪称逐次收到步骤 3、4 的 FNZ 事件。

## 9. 当前 UW 对齐检查

### 9.1 与 OP V2 参考文档

| 项目 | 文档/代码证据 | 判断及影响 |
| --- | --- | --- |
| B/S 接收确认 | Handler 调用 `confirmEntryReceived`，只写 `opOrderNo/opReceivedAt` | 与文档“不更新 workflowCode”一致；不可绕过 handler 误用另一个 `confirmEntry` 分支 |
| Sell 送基金公司 | 文档第 3 章第 3 步标题是 BOOKING_TO_FUND_HOUSE，但 JSON `type` 是 ORDER_ENTRY_CONFIRM，响应仍 WF04 | 示例错误；实际独立 handler 要求 B/S、已收单、OP 号匹配，推进 WF05 |
| DP 拉单状态 | 文档示例 DP 是 WF04；`OrderPendingQueryHandler` 允许 WF03/WF04 | 示例没有覆盖当前主要 WF03 路径 |
| DP 录入及完成 | `OrderEntryConfirmHandler` 对 DP 要求 WF03；`handleCompleteDepositExecution` 正常完成也要求 WF03 | 若实际拉出 WF04 的历史 DP，按文档直接录入会被拒绝；这是需要修正/迁移处理的实际契约缺口 |
| 拉单 workflowCode | 文档携带过滤条件；handler 明确自行决定允许状态 | 不能依赖传入 workflowCode 控制拉取范围 |
| 拉单 pageSize | 文档多处传 1000；当前 handler 查询列表并整体输出，没有使用请求 pageSize 分页 | 文档表达与实现不同；迁移或大批量消费需关注负载和重复处理 |
| SW 初始拉单 | 文档改为 WF06；handler 也使用待转出处理 | 一致 |
| SW 主单/腿完成 | 文档列 WF07/09、17/18、10；代码腿确认时处理持仓，所有腿完成后主单才完成 | 总体链路对应，但不能把示例响应 workflow 当作主单实时状态 |
| Buy with DP / Sell with WD | 当前有 WF27/WF29、bundle 关系和两个生命周期监听器 | OP 五类基础示例没有完整表达组合编排；FNZ 迁移必须纳入 |
| 幂等 | 当前公共入口重复 requestId 返回错误；部分业务方法另有重复保护 | 有既有保护，但不等同 FNZ 缓存响应策略，也不等于支持所有乱序/部分成交情形 |

这些为本次静态核查确认点，不是全量 OP 回归通过声明。未改原 OP 文档及业务代码，避免将接口评估顺手变成行为修复。

### 9.2 与 FNZ 文档

| 领域 | UW 当前可复用部分 | 尚缺的对齐工作 | 优先级 |
| --- | --- | --- | --- |
| 外部通信 | 既有审计、账户锁、业务服务 | FNZ 鉴权、客户端、发送任务、失败恢复、查询同步 | P0 |
| 主数据 | 客户/产品账户、基金和银行资料 | FNZ hierarchy、instrument、bank、wrapper 映射与权限核对 | P0 |
| DP | 收据、支付方式、现金入账、Buy 解锁 | 支付方式、到账/费用口径、Source ID、FPX 责任、支付结果同步 | P0 |
| WD | 审批、预留与释放、Sell 后解锁 | FNZ nominated bank、可出金余额、银行完成语义和退汇处理 | P0 |
| B/S | 本地下单、权限、审批、预留、成交记账 | batch/order/trade/execution 多级关联；含费预算、分次成交和结算聚合 | P0 |
| SW | 主单与 SS/SB 腿、腿确认与完成 | 原生 Switch、无外部腿键关联、多批次、分腿顺序及失败补偿 | P0 |
| 状态 | 既有 workflow engine 与历史 | 资源原始状态、内部事件映射、乱序/重复/跳跃回报处理 | P0 |
| PRS/EPF | 已有专门账户和交易分支 | 租户产品支持及 A/B 子账户、缴款/赎回渠道契约 | 涉及此业务时 P0 |
| 台账与对账 | UW trust/holding 及本位币字段 | 与 FNZ 已结算/未结算、可用/预留余额口径一致 | P0 |
| 可运维性 | 既有 OP 审计记录 | FNZ 请求/资源关联、重试队列、补偿、日终差异报告 | P0 |

“可复用”只说明业务基础存在，不表示可以原样调用所有 OP 方法；当前服务方法含实际资金/持仓副作用，适配层必须在正确时点驱动。

### 9.3 当前 UW 具体要改哪些地方

以下是**待实施清单**。本次只补文档；没有新增下列客户端、表、字段或状态，也没有改动业务代码。推荐在 fund 服务内按现有模式增加 FNZ 接入，保留 OP 行为；不为这次接入重写通用 workflow 引擎。

| 编号 | 现有位置/新增位置 | 当前行为或缺口 | 必须改成什么 | 验收点 |
| --- | --- | --- | --- | --- |
| W01 | 新增 FNZ 接入及发送任务；与现有下单/审批服务衔接 | OP 拉取 UW 订单，没有 FNZ 发送闭环 | 根据审批/资料就绪条件创建一次外部资源；持久化发送版本、requestId、未知结果与恢复状态 | 创建成功后本地保存失败仍能恢复，不双发 |
| W02 | `TrnOrder`、`TrnSwitchOrder` 关联的外部资源映射记录（新增，具体表名待实现） | 现有 `opOrderNo/opSwitchOrderNo/opReceivedAt` 面向 OP | 增加 provider 和主/子单→batch/order/payment/source 的一对多关联；Trade/Execution 另存明细；不把 FNZ 号塞进 OP 字段混用 | 同名外部号、多个 batch、多腿及跨 provider 不串单 |
| W03 | 新增 FNZ 查询同步及事实归一化服务 | 当前由 OP handler 主动回写 | 查询 Order/Payment/Trade，保存原状态、来源时间/观察时间，执行 G0～G5，统一推送/轮询处理入口 | 重复、乱序、缺字段、终态冲正不误推进 |
| W04 | `OrderEntryConfirmHandler` / `confirmEntryReceived` / `BookingToFundHouseHandler` | 接收与送单不同；后者依赖 OP 号和 opReceivedAt | 为 FNZ 增加等价受理/送单领域入口，校验 FNZ 关联；保留 OP handler 原契约 | Authorised 不推进 WF05，Placed 才按条件推进 |
| W05 | `TrnOrderOpServiceImpl.confirmNormalBuyExecution`、`confirmPrsBuyExecution`、`handleSuccessfulExecution` | 成交确认阶段已结算预留、增加持仓；B 最终完成跳过账务 | FNZ 路径拆分“成交记录”和“结算记账”；保留 PRS 子账户与 Wrap/EPF 分支，不能直接移动所有 OP 账务代码 | 成交未结算时不误增加可用资产；结算只处理一次 |
| W06 | `OrderUnitConfirmHandler`、`TrnOrderOpServiceImpl.confirmSellProceeds/settleSellProceeds/settleSellExecution` | WF16 前已结算份额并在普通账户贷记现金 | FNZ 按明细区分已售、未结算、已结算与可用现金；全量快照不能重复贷记；Sell 完成后才解锁 WD | 无提前出金、无二次现金贷记、部分取消仅释放剩余 |
| W07 | `SwitchOrderServiceImpl.confirmSwitchLeg/applyExecution/completeProcessedLeg/requireAllLegsUpdated/completeMasterIfAllLegsCompleted` | 腿确认即更新持仓；完成单腿要求其他腿至少经过更新阶段 | FNZ 腿内多次成交及独立结算；拆开确认与记账；调整 FNZ 专属全腿门禁，保留 OP 路径；主单汇总关联完整性和账务结果 | 卖出先结算、买入后释放；买腿失败；主单不提前完成 |
| W08 | `DepositWorkflowConfig`、`DepositOrderServiceImpl`、`handleCompleteDepositExecution` | 线下 WF03 与历史 WF04 不同；FPX 有独立路径；晚期取消路径不足 | 明确 FNZ 线下入金入口及历史兼容；G4 后一次贷记；补未记账支付的确认取消；FPX 仅一个入账责任主体 | WF04 历史单不被直接拒绝或重复送出；取消后不会误解锁 Buy |
| W09 | `WithdrawalWorkflowConfig`、`WithdrawalServiceImpl`、`handleWithdrawalExecution`、撤销策略 | 已有预留/扣除/释放和本地取消转换 | FNZ 受理后先请求外部撤单，最终确认后释放；加入银行完成/退汇处理；避免 04→05 的旧入口误用 | 超时不释放，已支付不能按未支付取消 |
| W10 | `BuyWithDepositLifecycleListener`、`SellWithWithdrawalLifecycleListener` | 根据 UW 完成事件解锁关联订单并预留资金 | 完成事件必须在 G4/G3 后产生；增加 provider/关联校验和可恢复处理；明确 FNZ 自动投资/卖出筹资与 UW 编排互斥 | DP 不双买、Sell 不双卖、WD 不提前激活 |
| W11 | `OrderWorkflowEngine`、`OrderEvent`、Buy/Sell/Deposit/Withdrawal/Switch workflow 配置 | 状态转换及历史/事件发布存在；没有 FNZ 恢复与独立处理进度 | 尽量复用业务转换；确需新事件时限定 fund 领域；增加受控补全、异常和取消门禁，保存真实外部时间与观察时间 | 缺失中间快照可恢复，历史不造假，旧 OP 测试不退化 |
| W12 | `TrustFundAppService`、`HoldingService` 及既有交易服务调用处 | 持仓/现金操作已有业务语义和幂等；未证明适合 FNZ 分次执行 | 优先在调用方与明细记录处按 Trade/结算部分去重，核对已有幂等键是否支持多次结算；必要处补已结算/未结算口径 | 两次不同成交都能正确处理，同一成交重放不重复 |
| W13 | `AccountTransactionLockExecutor`、既有审计和新增 FNZ 处理记录 | OP 有账户锁和 requestId 审计，不等于 FNZ 缓存/成交幂等 | 复用账户锁边界；FNZ 请求重试键与入站成交/支付去重键分开；业务写入与处理标记同事务 | 并发查询/推送、进程重启后不重复记账 |
| W14 | 订单查询 DTO/API、前台订单详情及权限（后续实施范围） | 只看一个 workflow 无法解释部分成交、待撤单和同步异常 | 保留原业务状态，同时展示必要的外部进度/部分成交/结算信息；用户不必看到技术 requestId | 不把 WF05 的部分成交显示成“完全未成交”，不把 FNZ Completed 直接显示为已结算 |

其中 W05/W06/W07 是与现有 workflow 对应时最容易漏掉的实质改造，不能仅做 DTO 字段转换。W14 涉及前端时应另按前端规则实施，本次不修改页面。

**账务时点的实施建议与边界：** FNZ 路径记录成交时保留未结算事实，按实际结算推进相应资产可用性与最终账务；如业务决定沿用 OP 在确认阶段的记账口径，则必须完整区分未结算资产、预留和可用资产，并验证不会提前出金/超卖。不能仅为了少改代码，把成交确认当作 FNZ 结算。这个选择涉及可观察业务行为，应在实施前获得业务确认；本文不替业务批准变更。

### 9.4 建议的最小持久化内容与执行顺序

不要求现在新增通用工作流框架。沿用现有分层，在 FNZ 接入范围内至少保存以下信息（逻辑分组，不是最终 DDL）：

| 数据组 | 必要内容 |
| --- | --- |
| 发送操作 | UW 单号/子单号、provider、操作种类、请求版本、x-requestid、正文摘要、发送状态、尝试次数、最后错误 |
| 外部资源关联 | tenant/provider、资源类型、资源 ID、UW 关联、方向/基金/币种、父批次、Payment Source |
| 外部快照 | 原始状态与响应、外部可用的更新时间、实际收到时间、同步游标/重查时间；不假定每个资源都有统一版本号 |
| 成交/结算事实 | Order/Trade/Execution 关联、数量/价格/费用/FX、实际结算/冲正信息及已处理版本或摘要；重复查询不累计重复记录 |
| 账务动作与结果 | 处理的业务事实键、动作类别、UW 账务引用、执行结果、剩余预留/待对账差额，足以恢复或补偿 |

ExecutionId/TradeId 的唯一范围、支付是否多次到账及更正标识需租户确认；使用包含 tenant/provider/父资源/动作的键，不假设裸 ID 全球唯一。外部缺少稳定标识时必须定义并验证替代关联规则，不能用数组下标或当前时间造去重键。

建议处理顺序：**网络获取快照 → 持久化待处理事实 → 关联校验 → 账户/订单锁 → 去重与前置条件 → 领域账务/状态动作 → 保存处理结果 → 可恢复的下游事件处理**。外部网络调用不放在长时间持有的账户数据库锁内。凡账务与状态不在同一事务边界，必须增加可恢复记录和对账，不能声称已经达到原子性。

### 9.5 对应本次新增设计的验收断言

| 编号 | 输入与初态 | 必须观察到的结果 |
| --- | --- | --- |
| WF-DP-01 | DP WF03，Payment Authorised/Placed | 不增加现金，关联 Buy 继续 WF27 |
| WF-DP-02 | DP Completed 满足 G4，连续处理两次 | 现金只贷记一次；Buy 仅按原授权规则解锁一次 |
| WF-WD-01 | WD WF04，取消请求已送出但结果未知 | 不扣除或释放整笔预留，记录待撤单 |
| WF-WD-02 | Sell 尚未满足 G3，FNZ Order 已 Completed | 关联 WD 仍 WF29，不发送 Withdrawal |
| WF-B-01 | Buy WF05，完整成交但未结算 | 记录 WF16/待结算事实；不把未结算资产当作已结算可用资产 |
| WF-B-02 | PRS 只收到一个必要子账户结果 | 不判整单全部结算；已处理子账户重放不重复入账 |
| WF-S-01 | Sell 部分成交后取消剩余 | 只释放剩余冻结；保留已执行部分及真实净额，不能全额释放 |
| WF-SW-01 | SS 已实际结算，SB 尚未释放 | 能保存 SS 结算事实；主单不完成；不伪造 SB WF09 |
| WF-SW-02 | 一卖两买，其中一买失败 | 不整组重发或撤回成功腿；保留事实并进入异常协调 |
| WF-REC-01 | UW WF04，首次获取已完整结算结果 | 补查足够证据后受控恢复，每个账务动作一次；历史明确标为补全 |
| WF-REC-02 | 已处理 Completed 后收到旧快照或冲正 | 旧快照不回退，冲正进入独立反向处理而非忽略 |

## 10. OP → FNZ 实施与切换

### 10.1 最小可落地改造

建议保留 UW 前台交易及审批流程，先增加清晰的 FNZ 接入模块和持久化关联，不进行无关业务重构：

1. **环境与数据准备**：FNZ 租户地址、scope、用户上下文、证书/IP，账户/基金/银行映射和可交易能力。
2. **发送持久化**：审批后在本地事务内写待发送任务；后台发送，记录 requestId、正文摘要、结果。处理“FNZ 成功但 UW 保存响应失败”的恢复。
3. **外部关联**：支持 provider、UW 主/子单、batch/order/payment/source/trade/execution ID；不能只复用一个 opOrderNo 字段。
4. **查询同步**：按已知未终态 ID 跟踪，辅以分页补漏；保留 FNZ 原报文、原状态和时间，执行去重与乱序控制。
5. **业务适配**：将 FNZ 事实转换成经过校验的 UW 业务动作，复用已确认的领域逻辑；必要处补部分成交、分腿结算和冲正处理。
6. **账务对账**：按账户、币种、基金/份额类别核对 cash、available、reserved、holding、unsettled、fees 和 FX，建立差异处理入口。

可用独立 bridge 先连接现有 OP 命令协议与 FNZ，降低对前台的影响，但它仍需完成上述映射、状态和账务工作。bridge 不应因为收到 FNZ `Authorised` 就伪造 OP 的成交/结算回调。

### 10.2 是否可把 OP 全部下线

**仅接通这五类交易不足以证明 OP 可整体下线。** 用户参考文档还包括开户/客户变更、RSP/eMandate、支付网关记录、基金信息/NAV、汇兑、自动出金、CN/DN、分红、转入转出等能力。

需要列出 OP 职责清单，逐项明确改由 FNZ、UW 或其他系统承担。即使五类下单成功，若基金价格、公司行动、余额与对账仍来自 OP，整个后端替换仍未完成。

### 10.3 切换顺序与在途订单

| 阶段 | 产出与进入下一阶段条件 |
| --- | --- |
| A. 合同确认 | 第 11 节关键问题得到租户回复，确认普通基金及 PRS/EPF 范围 |
| B. UAT 闭环 | 普通现金 DP/WD/B/S/SW 全链路、失败及对账场景通过 |
| C. 特殊流程 | Buy with DP、Sell with WD、FPX、PRS/EPF、多币种及费用覆盖范围内全部通过 |
| D. 数据演练 | 账户/基金/银行、已结算/在途资产、冻结与订单映射迁移，差额清零或获得业务签认 |
| E. 受控切换 | 按账户或明确批次划定 provider，记录生效点，禁止同一资产池无约束双路交易 |
| F. 收尾 | OP 在途订单收完结果并对账；确认全部 BO 依赖替代后再关闭相应 OP 通道 |

优先让 OP 已受理订单在 OP 完成，FNZ 承接划定切换后的新订单。若必须迁移在途订单，需要逐单区分未提交、已受理、已成交未结算及 Switch 部分完成，并由两方确认如何转移；不能在 FNZ 重新创建来“补齐数据”。

并行验证可以比对数据和使用隔离 UAT 账户；**不能把同一真实订单同时发送 OP 和 FNZ**。一旦 FNZ 已发生真实交易，回滚不再是改开关：应暂停新单、保留 FNZ 跟踪并完成结算/补偿，再决定资产和后续订单归属。

### 10.4 可实现程度与工作量判断

普通现金基金五类业务的通用 API 基础存在，适配实施具有可行性。影响范围至少包括 fund 集成、主数据映射、状态/账务、同步审计、对账、测试和数据迁移；不是 URL 或 DTO 替换级工作。

目前缺少租户开通清单、状态/结算样例和特殊产品约定，不能负责任地给出固定工期或“100% 无缝切换”的承诺。先用一个现金账户、两到三个基金做五类端到端 POC，获得真实请求、回报和对账证据后再拆分实施估算。

## 11. 待 FNZ / 业务确认清单

| 问题 | 所需交付 | 不确认的后果 |
| --- | --- | --- |
| UOBMY 实际启用哪些 endpoints/scopes？ | 租户能力清单、UAT 地址及技术账号 | 通用文档有接口但租户无法调用 |
| MYR、OB、Cheque、FPX 的真实支付方式？ | DepositMethod/PaymentMethod 枚举及支付时序 | 指令创建与银行收款职责混乱 |
| WW/WWN/PRS/EPF 对应 wrapper？ | 账户层次、子账户、产品权限映射 | 普通交易可下但特殊产品错误 |
| PRS A/B、EPF 如何买卖/转换及结算？ | 请求与完成样例、资金去向 | 错误贷记现金或错误分配份额 |
| Deposit/Withdrawal 的 PaymentId 与来源 ID 关系？ | 创建、查询、撤销完整样例 | 撤错资源或无法恢复关联 |
| Order Completed 与实际结算是什么关系？ | B/S/SW 各阶段回报、Trade 字段填充时点 | 提前完成或重复入账 |
| 是否提供事件/回调与重放？ | 事件规范、签名、顺序、去重、重试和补漏机制 | 仅靠假设回调会丢状态 |
| 部分成交、分批结算、NAV 修正、冲正如何表示？ | 全生命周期异常样例 | 单次确认模型无法保真 |
| INTRA/INTER Switch 支持和收费差异？ | 同/跨基金公司、多腿、多币种及取消规则 | 独立 Sell+Buy 不等价于 Switch |
| 费用/税费/汇率由谁最终决定？ | 逐项字段与含费/净额/本位币口径 | 余额、收益和对账差异 |
| 超时后的业务关联查询及幂等期限？ | 租户幂等保留时间、未知结果恢复流程 | 缓存过期后二次下单 |
| rate limit、分页一致性、日切与节假日？ | SLA、限流约束、MYT/UTC 与 cutoff 约定 | 同步遗漏、交易日偏差 |
| 开户、RSP、NAV、分红、汇兑、账单等 OP 现有职责？ | 功能责任矩阵和替代接口 | 五类接口上线后 OP 仍不能下线 |

## 12. 验收场景

### 12.1 业务闭环

| 业务 | 必测场景 | 验收结果 |
| --- | --- | --- |
| DP | 线下到账、金额/费用差异、重复完成、撤销、银行退回；FPX 按最终范围 | 一笔真实到账只贷记一次；关联 Buy 只触发一次 |
| WD | 余额不足、未 nominated 银行、正常支付、撤销、退汇、重复回报 | 冻结/扣款/释放可追溯且与实际支付一致 |
| Buy | 金额/比例、含费/不含费、最小金额、失败、多次成交、结算和冲正 | 实际份额、成本、费用、现金及本位币与 FNZ 一致 |
| Sell | 份额、金额、全仓、部分成交后撤单、PRS/EPF 去向 | 无超卖；预留、持仓扣减和实际收入吻合 |
| Switch | 1→1、1→多、多→多、费用、跨币种、腿乱序、转出成功转入失败 | 主/腿关联完整；无重复转换；主单完成不早于必要腿与结算 |
| Buy with DP | 到账前等待、到账后审批/下单、DP 失败 | 无提前买入、无 UW/FNZ 双重自动买入 |
| Sell with WD | Sell 未完等待、净额变化、部分失败、WD 失败 | 无提前出金、无双重 disinvestment |

### 12.2 接入与迁移

1. 相同请求重复发送、修改 body 误用旧 ID、幂等过期后重试，均不会产生重复交易。
2. FNZ 成功后本地保存失败、同步进程崩溃、重复/乱序数据、分页中途变更，能够恢复并对账。
3. 401/403、400、422、500/503、超时及未知扩展状态分类清楚，未决结果不误标拒绝或完成。
4. OP 与 FNZ 订单按 provider 隔离；旧 OP 回写不会修改 FNZ 订单；切换后禁止同单双发。
5. 迁移前后按账户/币种/基金核对结算现金、冻结、可用余额、持仓、未结算、成本和费用。
6. 撤单和冲正必须在已成交/未成交及已结算/未结算组合下验证，不只测试“未成交撤单”。
7. 验收凭据包含 UW 单号、FNZ resource ID、脱敏请求响应、状态历史、账务差额和处理结论。

本次文档交付检查：核对核心 paths/operation/schema、示例 JSON 结构、引用路径和证据来源；仅文档变更，未运行 Java/前端业务测试，也未执行 FNZ 业务 API 联调。上述表格是后续上线验收要求，不是已通过的测试结果。

## 13. 代码证据索引

路径相对于项目根目录；行号为本次核查时位置，后续代码变化需重新核对。

| 编号 | 文件 / 入口 | 证据 |
| --- | --- | --- |
| C01 | [OpCommandController.java](../../wealth-fund-service/src/main/java/tech/tongyu/wealth/fund/controller/op/OpCommandController.java) :15–20 | `/op/commands` 入口 |
| C02 | [OrderPendingQueryHandler.java](../../wealth-fund-service/src/main/java/tech/tongyu/wealth/fund/op/handler/OrderPendingQueryHandler.java) :140–218 | 自行选择 workflow、排除已接收、DP WF03/WF04、SW WF06、整体列表输出 |
| C03 | [OrderEntryConfirmHandler.java](../../wealth-fund-service/src/main/java/tech/tongyu/wealth/fund/op/handler/OrderEntryConfirmHandler.java) :64–85、134–146 | 各类型录入前置状态，以及 B/S/DP/WD 只标记接收 |
| C04 | [BookingToFundHouseHandler.java](../../wealth-fund-service/src/main/java/tech/tongyu/wealth/fund/op/handler/BookingToFundHouseHandler.java) :43–105 | 独立 BOOKING 命令、类型/OP 号/已收单校验及重复保护 |
| C05 | [TrnOrderOpServiceImpl.java](../../wealth-fund-service/src/main/java/tech/tongyu/wealth/fund/service/impl/transaction/TrnOrderOpServiceImpl.java) :235–247、279–318、401–437、761–781、970–1004、1018–1026、1096–1123 | 接收标记；Buy/PRS、Sell 成交确认时的实际账务副作用；DP 完成、WD 结算；Buy 最终完成跳过重复结算 |
| C06 | [BuyWorkflowConfig.java](../../wealth-fund-service/src/main/java/tech/tongyu/wealth/fund/workflow/config/BuyWorkflowConfig.java)、[SellWorkflowConfig.java](../../wealth-fund-service/src/main/java/tech/tongyu/wealth/fund/workflow/config/SellWorkflowConfig.java) | B/S 审批、送单、成交确认、执行/拒绝状态 |
| C07 | [DepositWorkflowConfig.java](../../wealth-fund-service/src/main/java/tech/tongyu/wealth/fund/workflow/config/DepositWorkflowConfig.java)、[DepositOrderServiceImpl.java](../../wealth-fund-service/src/main/java/tech/tongyu/wealth/fund/service/transaction/impl/DepositOrderServiceImpl.java) :216–220 | 线下/收据/FPX 的不同初始状态和完成链路 |
| C08 | [WithdrawalWorkflowConfig.java](../../wealth-fund-service/src/main/java/tech/tongyu/wealth/fund/workflow/config/WithdrawalWorkflowConfig.java) | 审批、Sell 等待、出金完成和拒绝 |
| C09 | [SwitchOrderServiceImpl.java](../../wealth-fund-service/src/main/java/tech/tongyu/wealth/fund/service/transaction/impl/SwitchOrderServiceImpl.java) :192–314、659–674、784–794 | 逐腿关联/确认/记账、完成前置及主单汇总 |
| C10 | [BuyWithDepositLifecycleListener.java](../../wealth-fund-service/src/main/java/tech/tongyu/wealth/fund/service/listener/BuyWithDepositLifecycleListener.java)、[SellWithWithdrawalLifecycleListener.java](../../wealth-fund-service/src/main/java/tech/tongyu/wealth/fund/service/listener/SellWithWithdrawalLifecycleListener.java) | 关联交易的等待、解锁、预留和失败终止 |
| C11 | [OpCommandApplicationServiceImpl.java](../../wealth-fund-service/src/main/java/tech/tongyu/wealth/fund/op/service/impl/OpCommandApplicationServiceImpl.java) :48–55、88–107 | 账户锁、requestId 去重返回和审计 |
| C12 | [WorkflowCodeEnum.java](../../wealth-dependencies/common-service-sdk/src/main/java/tech/tongyu/wealth/comm/enums/WorkflowCodeEnum.java) | WF 状态真实枚举，包含 WF27/WF29 |
| C13 | [gateway application.yml](../../wealth-gateway/src/main/resources/application.yml) :77–82 | `/openapi/fund/**` StripPrefix=2 |
| C14 | [OrderWorkflowEngine.java](../../wealth-fund-service/src/main/java/tech/tongyu/wealth/fund/workflow/OrderWorkflowEngine.java) :67–95、155–165 | workflow 持久化、历史与 OrderTransitionedEvent；恢复处理不能绕过 |
| C15 | [TrnOrder.java](../../wealth-fund-service/src/main/java/tech/tongyu/wealth/fund/model/entity/transaction/TrnOrder.java)、[TrnSwitchOrder.java](../../wealth-fund-service/src/main/java/tech/tongyu/wealth/fund/model/entity/transaction/TrnSwitchOrder.java) | 当前主/腿订单实体；新增 FNZ 关联时的业务锚点 |
| C16 | [OrderUnitConfirmHandler.java](../../wealth-fund-service/src/main/java/tech/tongyu/wealth/fund/op/handler/OrderUnitConfirmHandler.java)、[BookingConfirmationHandler.java](../../wealth-fund-service/src/main/java/tech/tongyu/wealth/fund/op/handler/BookingConfirmationHandler.java) | 实际调用 confirmSellProceeds / confirmBuyExecution，不能当成无副作用状态更新 |
| C17 | [AccountTransactionLockExecutor.java](../../wealth-fund-service/src/main/java/tech/tongyu/wealth/fund/service/transaction/AccountTransactionLockExecutor.java)、[TrustFundAppService.java](../../wealth-fund-service/src/main/java/tech/tongyu/wealth/fund/service/trust/TrustFundAppService.java)、[HoldingService.java](../../wealth-fund-service/src/main/java/tech/tongyu/wealth/fund/service/holding/HoldingService.java) | 现有账户锁、现金和持仓服务边界 |

接口规范与代码冲突时，应分别保留“目标协议”和“当前实现”的证据，再决定修改。不要用本评估稿里的建议映射覆盖已运行的业务状态或账务逻辑。
