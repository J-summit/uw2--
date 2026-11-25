

| Date       | Author | Change Description                                           | Version |
| ---------- | ------ | ------------------------------------------------------------ | ------- |
| 2026-08-11 | majie  | Update[Buy flow](#change-buy): `ORDER_ENTRY_CONFIRM` only updates `opReceivedAt` and does not update `workflowCode`; `BOOKING_TO_FUND_HOUSE` advances the order to `WF00000005`. | V2.0    |
| 2026-08-11 | majie  | Update[Sell flow](#change-sell): `ORDER_ENTRY_CONFIRM` only updates `opReceivedAt` and does not update `workflowCode`; `BOOKING_TO_FUND_HOUSE` advances the order to `WF00000005`. | V2.0    |
| 2026-08-11 | majie  | Update[Withdrawal flow](#change-wd): `ORDER_ENTRY_CONFIRM` only updates `opReceivedAt`; `workflowCode` and all other fields remain unchanged. | V2.0    |
| 2026-08-11 | majie  | Update [Deposit flow](#change-dp): deposit orders default to `WF00000003`; `ORDER_ENTRY_CONFIRM` only updates `opReceivedAt`, while `workflowCode` and all other fields remain unchanged. | V2.0    |

# OP System Integration with UWealth Unified API Demo

## Table of Contents

- [1. Document Overview](#1-document-overview)
- [2. API Endpoint](#2-api-endpoint)
- [3. Authentication](#3-authentication)
- [4. Unified Request Format](#4-unified-request-format)
- [5. Unified Response Format](#5-unified-response-format)
- [6. `type` List](#6-type-list)
- [7. Order Type `orderType`](#7-order-type-ordertype)
- [8. Workflow Status Codes](#8-workflow-status-codes)
- [9. Logical API 1: OP Pulls Pending Orders](#9-logical-api-1-op-pulls-pending-orders)
- [10. Logical API 2: OP Entry Confirmation](#10-logical-api-2-op-entry-confirmation)
- [11. Logical API 3: OP NAV Confirmation](#11-logical-api-3-op-nav-confirmation)
- [12. Logical API 4: OP Unit Confirmation](#12-logical-api-4-op-unit-confirmation)
- [13. Logical API 5: OP COMPLETED](#13-logical-api-5-op-completed)
- [14. Logical API 6: OP Rejects Orders](#14-logical-api-6-op-rejects-orders)
- [15. Logical API 7: OP Pushes Transactions](#15-logical-api-7-op-pushes-transactions)
- [16. Idempotency Rules](#16-idempotency-rules)
- [17. Error Code Demo](#17-error-code-demo)
- [18. Notes](#18-notes)
- [19. Items To Be Supplemented](#19-items-to-be-supplemented)

## 1. Document Overview

This document describes the business integration approach for transactions, client information, and related data between the OP system and UWealth.

The OP system calls UWealth through a fixed HTTP URL. Different business actions are distinguished by the `type` field in the request body, and business parameters are placed under the `request` field.

This is a demo version. Fields, error codes, and special business rules still need to be supplemented based on the actual OP payloads.

### 1.1 Communication Flow by `orderType`

OP initiates every request shown here. The envelope field `type` selects the command. On a pending-order query, `request.orderTypes` selects the order families. On a transaction push, each item's `type` identifies the transaction to post. The diagrams use `WF04` as shorthand for `WF00000004` and the same convention for other workflow codes. Request and response examples are in the [v2 OP API reference](v2-uw2-op-API.md).

#### Workflow status reference

| Diagram code | API `workflowCode` | Workflow stage | 业务含义 |
| --- | --- | --- | --- |
| WF01 | `WF00000001` | Pending supervisor approval | 等待主管审批。 |
| WF02 | `WF00000002` | Pending client approval | 等待客户确认交易。 |
| WF03 | `WF00000003` | Pending client payment | 等待客户付款。入金单在此状态可由 OP 首次签收并确认到账。 |
| WF04 | `WF00000004` | Pending processing | 等待 OP 处理。申购、赎回单等待送交基金公司，出金单等待付款。 |
| WF05 | `WF00000005` | Pending pricing confirmation | 申购或赎回已送交基金公司，等待 OP 回传成交净值、份额和金额。 |
| WF06 | `WF00000006` | Pending switch-out processing | 基金转换等待 OP 处理转出。OP 在此状态拉取转换主单。 |
| WF07 | `WF00000007` | Pending switch-out confirmation | 转出子单等待 OP 确认卖出份额。 |
| WF08 | `WF00000008` | Pending switch-in processing | 转入子单等待 OP 处理买入。 |
| WF09 | `WF00000009` | Pending switch-in confirmation | 转入子单等待 OP 确认买入金额。 |
| WF10 | `WF00000010` | Complete transaction | 交易完成。基金转换逐笔结算，全部子单完成后主单才完成。 |
| WF11 | `WF00000011` | Supervisor reject | 主管拒绝审批，交易结束。 |
| WF12 | `WF00000012` | Client reject | 客户拒绝确认，交易结束。 |
| WF13 | `WF00000013` | Reverse transaction | 交易冲销。 |
| WF14 | `WF00000014` | Void transaction | 交易作废。 |
| WF15 | `WF00000015` | Administrator reject | 后台拒绝交易。在图示流程中，OP 回传拒绝结果后，订单以此状态结束。 |
| WF16 | `WF00000016` | Pending settlement | 申购或赎回的成交结果已确认，等待 OP 结算。 |
| WF17 | `WF00000017` | Pending switch-out execution | 转出子单的卖出份额已确认，等待结算。 |
| WF18 | `WF00000018` | Pending switch-in execution | 转入子单的买入金额已确认，等待结算。 |
| WF19 | `WF00000019` | Partially paid | 已支付部分款项，仍有余额待付。 |
| WF20 | `WF00000020` | Advisor cancellation | 顾问已取消交易。 |
| WF21 | `WF00000021` | Pending payment gateway processing | 等待 FPX 支付网关处理付款。 |
| WF22 | `WF00000022` | Pending processing | 通用待处理状态。v2 枚举未指定具体处理环节。 |
| WF23 | `WF00000023` | Pending supporting document upload | 等待客户上传凭证，例如付款收据。 |
| WF24 | `WF00000024` | Pending FPX payment | 等待客户通过 FPX 付款。电子扣款授权流程中，确认付款后银行明细进入 WF10。 |
| WF25 | `WF00000025` | Pending termination | 等待办理终止。 |
| WF26 | `WF00000026` | Terminated | 终止处理已完成。 |
| WF27 | `WF00000027` | Pending deposit completion | 在入金并申购流程中，申购单等待关联入金单完成。 |
| WF28 | — | Undefined in v2 | 第 7 节的转换示例提及 WF28，当前 v2 工作流枚举未定义该状态。 |
| WF29 | `WF00000029` | Pending sell completion | 在赎回并出金流程中，出金单等待关联赎回单完成。 |

#### UWealth integration overview

```mermaid
flowchart TD
    OP["OP system"] -->|"POST /openapi/fund/op/commands"| GW["UWealth gateway"]
    GW -->|"POST /op/commands"| UW["Fund service routes by command type"]
    UW --> P["Pull and process UWealth orders"]
    UW --> T["Post OP transactions"]
    UW --> R["Query plans and report RSP results"]
    UW --> M["Synchronize client and fund data"]
    P --> F["B / S / SW<br/>Fund booking and settlement"]
    P --> C["DP / WD<br/>Cash receipt and completion"]
    T --> H["Notes, interest, dividends,<br/>transfers and unit splits"]
    T --> X["Currency conversion<br/>and automatic withdrawal"]
```

`ORDER_PENDING_QUERY` returns eligible orders awaiting OP receipt. For B, S, DP and WD, the first successful `ORDER_ENTRY_CONFIRM` records `opOrderNo` and `opReceivedAt`. The order keeps its current workflow and drops out of subsequent pending queries.

#### B - Buy (normal, PRS and EPF)

<a name="change-buy"></a>

```mermaid
sequenceDiagram
    participant UW as UWealth
    participant OP as OP
    OP->>UW: ORDER_PENDING_QUERY for B
    UW-->>OP: Buy order at WF04
    OP->>UW: ORDER_ENTRY_CONFIRM
    OP->>UW: BOOKING_TO_FUND_HOUSE
    UW->>UW: Advance from WF04 to WF05
    alt Booking accepted
        OP->>UW: BOOKING_CONFIRMATION with units, NAV and amounts
        alt Normal buy
            UW->>UW: Record execution and credit fund units
        else PRS buy
            UW->>UW: Apply each reported sub-account execution to the same order
        else EPF buy
            UW->>UW: Credit fund units using EPF funding
        end
        UW->>UW: Master order at WF16
        OP->>UW: SETTLEMENT
        UW-->>OP: Buy completed at WF10
    else Booking rejected at WF05
        OP->>UW: BOOKING_CONFIRMATION with status 0
        UW-->>OP: Buy rejected at WF15
    end
```

The PRS example reports WP7/A and WP3/B under one `uwOrderNo`, each with its own OP execution ID, units and amounts. The first successful settlement completes the master order. UWealth accepts a subsequent PRS success notification without posting a second time. EPF uses the same command sequence and bypasses settlement of reserved trust cash. Before fund-house booking, OP can also reject a buy at WF04 with `ORDER_REJECT`.

#### S - Sell

<a name="change-sell"></a>

```mermaid
sequenceDiagram
    participant UW as UWealth
    participant OP as OP
    OP->>UW: ORDER_PENDING_QUERY for S
    UW-->>OP: Sell order at WF04
    OP->>UW: ORDER_ENTRY_CONFIRM
    alt Rejected before booking
        OP->>UW: ORDER_REJECT
        UW-->>OP: Rejected at WF15
    else Sent to fund house
        OP->>UW: BOOKING_TO_FUND_HOUSE
        UW->>UW: Advance from WF04 to WF05
        alt Redemption confirmed
            OP->>UW: ORDER_UNIT_CONFIRM with sold units, NAV and proceeds
            UW->>UW: Record execution at WF16
            OP->>UW: SETTLEMENT
            UW-->>OP: Sell completed at WF10
        else Redemption rejected
            OP->>UW: ORDER_UNIT_CONFIRM with status 0
            UW-->>OP: Rejected at WF15
        end
    end
```

The sell booking example in the v2 reference repeats the entry receipt. The command that advances a sell to WF05 is `BOOKING_TO_FUND_HOUSE`.

#### WD - Withdrawal

<a name="change-wd"></a>

```mermaid
sequenceDiagram
    participant UW as UWealth
    participant OP as OP
    OP->>UW: ORDER_PENDING_QUERY for WD
    UW-->>OP: Withdrawal at WF04 with payment destination
    OP->>UW: ORDER_ENTRY_CONFIRM
    alt Withdrawal paid
        OP->>UW: COMPLETED
        UW->>UW: Settle reserved funds and complete at WF10
    else Withdrawal rejected
        OP->>UW: ORDER_REJECT
        UW->>UW: Release reserved funds and reject at WF15
    end
```

#### DP - Deposit (cheque or online banking)

<a name="change-dp"></a>

```mermaid
sequenceDiagram
    participant UW as UWealth
    participant OP as OP
    OP->>UW: ORDER_PENDING_QUERY for DP
    UW-->>OP: Deposits at WF03 or WF04
    alt Deposit at WF03
        OP->>UW: ORDER_ENTRY_CONFIRM
        alt Payment verified
            OP->>UW: COMPLETED
            UW->>UW: Credit trust cash and complete at WF10
        else Payment rejected
            OP->>UW: ORDER_REJECT
            UW->>UW: Reject at WF15
        end
    else Deposit at WF04 as in the v2 pull example
        Note over OP,UW: First entry confirmation and normal completion both require WF03
    end
```

#### SW - Switch between funds

A switch has one master order and one or more sell (SS) and buy (SB) legs. Entry confirmation maps each `switchOrderNo` to its `opSwitchOrderNo`. Subsequent confirmations identify both the group and the individual leg.

```mermaid
sequenceDiagram
    participant UW as UWealth
    participant OP as OP
    OP->>UW: ORDER_PENDING_QUERY for SW
    UW-->>OP: Master at WF06 with switch legs
    OP->>UW: ORDER_ENTRY_CONFIRM with master and leg OP numbers
    UW-->>OP: SS at WF06 and SB at WF08
    OP->>UW: UPDATE_WORKFLOW for each leg
    UW->>UW: SS advances to WF07 and SB to WF09
    OP->>UW: SW_ORDER_UNIT_CONFIRM for SS
    UW->>UW: Apply sell-leg execution at WF17
    OP->>UW: SW_AMOUNT_CONFIRM for SB
    UW->>UW: Apply buy-leg execution at WF18
    loop Each sell leg
        OP->>UW: SETTLEMENT for SS
        UW-->>OP: Sell leg at WF10
    end
    loop Each buy leg after all sell legs have settled
        OP->>UW: SETTLEMENT for SB
        UW-->>OP: Buy leg at WF10
    end
    UW->>UW: Complete master at WF10 once every leg is at WF10
```

WF07, WF09, WF17 and WF18 in this sequence are leg states. For settlement, `uwOrderGrpNo` identifies the master and `uwOrderNo` identifies the leg.

#### OP-originated notes, transfers, distributions and interest

OP sends `UPDATE_ORDER_FROM_OP` directly. UWealth resolves the account and, for fund transactions, the fund. The response identifies the resulting order and the cash or holding effect for each item.

```mermaid
sequenceDiagram
    participant UW as UWealth
    participant OP as OP
    OP->>UW: UPDATE_ORDER_FROM_OP with transaction items
    alt Previously posted event
        UW-->>OP: DUPLICATE with no second posting
    else New event
        alt Cash transaction
            UW->>UW: Credit CN, DVP or IN, or debit DN
        else Fund holding transaction
            UW->>UW: Add units for TI or DVR, remove units for TO, adjust units for US
        else Wrap fee invoice
            UW->>UW: Match WFDN by account and invoice reference
        end
        UW-->>OP: Per-item status, workflow and posting details
    end
```

| Item `type` | UWealth `orderType` | Business outcome |
| --- | --- | --- |
| CN / DN | CN / DN | Credit note adds trust cash. Debit note debits the trust. The v2 examples post at WF10. A DN with no matching trust returns `SKIPPED_MISSING_TRUST`. |
| TI / TO | TI / TO | Transfer units and their associated cost into or out of the holding. Both v2 examples post at WF10. |
| US | US | Apply the unit split to the holding. The v2 example posts at WF10. |
| DVR / DVP | DV | Reinvest the dividend in fund units (DVR) or credit trust cash (DVP). Both v2 examples use WF10. |
| WFDN | DN | Create an unpaid wrap-fee invoice at WF02 in the v2 example. A later matching event can debit the existing invoice. A missing trust returns `SKIPPED_MISSING_TRUST`. |
| IN | IN | The UWealth handler credits interest to trust cash. The OP demo sender's transaction-type list excludes IN. |

The v2 reference marks DVR, DVP and WFDN examples `ignore`. The table describes the handlers present in UWealth. FS (force sell), listed in section 7, has no dedicated v2 OP example or pending-query route.

#### Currency conversion and automatic withdrawal

```mermaid
sequenceDiagram
    participant UW as UWealth
    participant OP as OP
    alt Currency conversion
        OP->>UW: CURRENCY_CONVERSION with CN and DN items
        UW->>UW: Post each currency credit or debit in request order
        UW-->>OP: Return submitted items on success
    else Automatic withdrawal for a non-wrap account
        OP->>UW: AUTO_WITHDRAWAL with CN details
        UW->>UW: Credit CN at WF10 and create a linked WD at WF04
        UW->>UW: Reserve withdrawal funds
        UW-->>OP: Return the CN number in UW_order_no
        OP->>UW: ORDER_PENDING_QUERY for WD
        UW-->>OP: Linked WD enters the withdrawal flow above
    end
```

#### Regular savings plan (RSP)

OP can query the plan, mandate, trust and payment context independently. The current `RSP_ORDER_RESULT` handler accepts a single confirmed execution. The composite success and rejection payloads illustrated under `RSP_EXECUTION_RESULT` in the v2 reference are deferred in the current command registry.

```mermaid
sequenceDiagram
    participant UW as UWealth
    participant OP as OP
    opt Read context as needed
        OP->>UW: RSP_ACTIVE_QUERY / RSP_MANDATE_QUERY
        UW-->>OP: Active plans / mandate records
        OP->>UW: RSP_TRUST_QUERY / RSP_PAYMENT_CONTEXT_QUERY
        UW-->>OP: Trust records / payment context
    end
    opt Confirm an e-mandate payment
        OP->>UW: EMANDATE_CONFIRMATION
        UW-->>OP: Bank detail advances from WF24 to WF10
    end
    OP->>UW: RSP_ORDER_RESULT for a confirmed execution
    UW->>UW: Validate the active plan and matching detail
    alt Fund plan
        UW->>UW: Create completed buy order B
    else Cash plan
        UW->>UW: Create completed deposit order DP
    end
    UW-->>OP: Plan, detail and order references with WF10
```

#### Client and fund data used by the order flows

These independent commands share the OP endpoint. They can run outside an order's workflow.

```mermaid
sequenceDiagram
    participant UW as UWealth
    participant OP as OP
    alt Open an account or add coverage for an existing client
        OP->>UW: CLIENT_ONBOARDING
        UW-->>OP: Client code
    else Maintain client details
        OP->>UW: CLIENT_UPDATE
        UW-->>OP: Update result
    else Maintain fund reference data
        OP->>UW: FUND_INFO_UPSERT
        UW-->>OP: Fund information result
    else Maintain fund prices
        OP->>UW: FUND_NAV_UPSERT
        UW-->>OP: Fund NAV result
    end
```

## 2. API Endpoint

### Test Environment

```http
POST http://xxxx/openapi/fund/op/commands
```

### Production Environment

```http
POST http://xxxx/openapi/fund/op/commands
```

## 3. Authentication

[openapi-integration-guide.md](openapi/openapi-integration-guide.md)

## 4. Unified Request Format

```json
{
  "type": "ORDER_ENTRY_CONFIRM",
  "version": "1.0",
  "requestId": "550e8400-e29b-41d4-a716-446655440000",
  "timestamp": 1778121000000,
  "request": {}
}
```

### 4.1 Common Fields

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `type` | string | Yes | Business action type |
| `version` | string | Yes | API version. Default: `1.0` |
| `requestId` | string | Yes | Request deduplication identifier. It must be globally unique. UUID is recommended. UWealth deduplicates by `requestId`; if the same `requestId` already exists, UWealth responds by skipping duplicate processing. |
| `timestamp` | number | Yes | OP request timestamp in milliseconds |
| `request` | object | Yes | Business parameters. The structure varies by `type`. |

### 4.2 Batch Transaction Rules

Each request is processed as one batch and follows an all-success or all-failure rule. Partial success is not allowed.

When `request` is a collection, UWealth must process all records in the collection within the same transaction. If validation or processing fails for any record, the whole request fails, all processed records must be rolled back, and a failure response must be returned.

## 5. Unified Response Format

UWealth uniformly returns `WealthResult<T>`.

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": {}
}
```

### 5.1 Response Fields

| Field | Type | Description |
| --- | --- | --- |
| `code` | string | Return code. `0` indicates success; any non-`0` value indicates failure. |
| `error` | string | Error message. It is `null` on success. |
| `success` | boolean | Whether the overall request succeeded. In batch APIs, this does not represent per-record status. |
| `data` | object | Business response data. Non-paginated APIs return the business object or result collection directly; paginated APIs return a pagination object. |

### 5.2 Non-Paginated Success Response Example

For non-paginated APIs, `data` is the business return value directly. It is not additionally wrapped with `type`, `requestId`, or `result`.

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": {
    "uwOrderNo": "OD251230150042173191",
    "opOrderNo": "OPORD202605070001",
    "workflowCode": "WF00000005"
  }
}
```

### 5.3 Paginated Success Response Example

For paginated APIs, `data` is a pagination object containing `totalCount` and `page`.

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": {
    "totalCount": 9224,
    "page": [
      {
        "uwOrderNo": "OD251230150042173191",
        "orderType": "B",
        "workflowCode": "WF00000004",
        "clientCode": "C0001",
        "fundCode": "FUND001",
        "currency": "MYR",
        "amount": 1000.00
      }
    ]
  }
}
```

### 5.4 Failure Response Example

When a request fails, `data` is usually empty. Whether business context is returned depends on the API implementation. A failed batch API means the entire request failed; some records cannot succeed while other records fail.

```json
{
  "code": "0200203",
  "error": "OP order number mismatch",
  "success": false,
  "data": null
}
```

## 6. `type` List

| type | Direction | Description |
| --- | --- | --- |
| `ORDER_PENDING_QUERY` | OP -> UWealth | OP pulls pending orders |
| `ORDER_ENTRY_CONFIRM` | OP -> UWealth | OP entry confirmation |
| `ORDER_NAV_CONFIRM` | OP -> UWealth | OP confirms buy NAV / unit / executed amount |
| `ORDER_UNIT_CONFIRM` | OP -> UWealth | OP confirms sell units / NAV / redemption amount |
| `COMPLETED` | OP -> UWealth | OP writes back final completion and advances the order to `WF00000010` |
| `ORDER_REJECT` | OP -> UWealth | OP rejects an order |
| `OP_TRANSACTION_PUSH` | OP -> UWealth | OP actively pushes transactions, such as dividend, unit split, and interest |
| `CLIENT_ONBOARDING` | OP -> UWealth | Synchronize client onboarding information |
| `CLIENT_UPDATE` | OP -> UWealth | Update client information |

## 7. Order Type `orderType`

| orderType | Description | Typical Flow |
| --- | --- | --- |
| `B` | Buy | WF02 -> WF04 -> WF05 -> WF16 -> WF10 |
| `S` | Sell | WF02 -> WF04 -> WF05 -> WF16 -> WF10 |
| `SW` | Switch | WF02 -> WF06 -> WF28 -> WF17 -> WF18 -> WF10 |
| `TI` | Transfer In | WF04 -> WF05 -> WF10 |
| `TO` | Transfer Out | WF04 -> WF05 -> WF10 |
| `DP` | Deposit | FPX / Cheque / Online Banking |
| `WD` | Withdrawal | WF02 -> WF04 -> WF05 -> WF10 |
| `DV` | Dividend | Written directly by OP, complete at WF10 |
| `US` | Unit Split | Written directly by OP, complete at WF10 |
| `DN` | Debit Note | WF19 -> WF10 |
| `CN` | Credit Note refund / adjustment | Written directly by OP, complete at WF10 |
| `FS` | Force Sell | WF04 -> WF05 -> WF16 -> WF10 |
| `IN` | Interest credit | Written directly by OP, complete at WF10 |
| `RSP` | Regular savings plan | Setup and execution follow different flows |

## 8. Workflow Status Codes

| workflowCode | Description |
| --- | --- |
| `WF00000002` | Pending Client Approval |
| `WF00000004` | Pending Processing, waiting for OP processing |
| `WF00000005` | Pending Confirmation |
| `WF00000016` | Pending Execution |
| `WF00000010` | Complete Transaction |
| `WF00000015` | Admin Reject |
| `WF00000019` | Partially Paid, used by Debit Note |

## 9. Logical API 1: OP Pulls Pending Orders

### 9.1 type

`ORDER_PENDING_QUERY`

### 9.2 Description

The OP system pulls orders waiting for OP processing from UWealth. By default, UWealth returns all orders waiting to be pulled by OP.

**`orderTypes` is an optional filter. If it is omitted, `null`, or an empty array**, it means all orders waiting to be pulled by OP should be returned.

Note: Deposit orders with `orderType=DP` and payment method `FPX` must be excluded. The specific filter field is to be supplemented.

### 9.3 Request Example

```json
{
  "type": "ORDER_PENDING_QUERY",
  "version": "1.0",
  "requestId": "550e8400-e29b-41d4-a716-446655440001",
  "timestamp": 1778121000000,
  "request": {
    "orderTypes": ["B", "S", "DP", "WD", "SW", "TI", "TO", "FS"],
    "pageSize": 1000
  }
}
```

### 9.4 Response Example

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": {
    "totalCount": 4,
    "page": [
      {
        "uwOrderNo": "OD260406102449381037",
        "orderType": "B",
        "workflowCode": "WF00000004",
        "accountCode": "S02005WW",
        "tradeDate": "2026-04-06 10:24:49.387",
        "trnCode": "UP",
        "stockCode": "F0000170SY",
        "amount": 15000,
        "unit": 0,
        "salesChargeRate": 0,
        "salesChargeAmount": 0,
        "otherFee": 0,
        "orderNo": "OD260406102449381037",
        "orderCurr": "MYR",
        "orderExRate": 1,
        "amountSC": 15000,
        "mode": "ONLINE",
        "remark": "",
        "taxAmount": 0
      },
      {
        "uwOrderNo": "OD260408105203588491",
        "orderType": "S",
        "workflowCode": "WF00000004",
        "accountCode": "L01129WWN",
        "tradeDate": "2026-04-08 10:52:03.593",
        "trnCode": "US",
        "stockCode": "F00001J6AB",
        "amount": 0,
        "unit": "24925.39",
        "salesChargeRate": 0,
        "salesChargeAmount": "0",
        "otherFee": "0",
        "orderNo": "OD260408105203588491",
        "orderCurr": 0,
        "orderExRate": 1,
        "amountSC": 0,
        "mode": "ONLINE",
        "remark": "",
        "taxAmount": "0"
      },
      {
        "uwOrderNo": "OD260410125537104695",
        "orderType": "DP",
        "workflowCode": "WF00000004",
        "accountCode": "C02806WW",
        "depositDate": "2026-04-10 12:55:37.107",
        "depositMethod": "105",
        "bankAccount": "27",
        "currency": "MYR",
        "amount": 30000,
        "salesChargeRate": "2.00",
        "salesChargeAmount": 587.31,
        "otherFee": "0",
        "orderNo": "OD260410125537104695",
        "taxAmount": "46.99"
      },
      {
        "uwOrderNo": "OD260410130307112334",
        "orderType": "WD",
        "workflowCode": "WF00000004",
        "accountCode": "K02028WWN",
        "notificationDate": "2026-04-10 13:03:07.113",
        "wdlType": "P",
        "withdrawCurrency": "MYR",
        "currency": "MYR",
        "amount": 20000,
        "orderNo": "OD260410130307112334"
      }
    ]
  }
}
```

## 10. Logical API 2: OP Entry Confirmation

### 10.1 type

`ORDER_ENTRY_CONFIRM`

### 10.2 Description

After OP completes internal entry, it writes back the OP order number. UWealth advances the order from `WF00000004` to `WF00000005`. `request` is a collection and supports submitting multiple orders at once.

### 10.3 Request Example

```json
{
  "type": "ORDER_ENTRY_CONFIRM",
  "version": "1.0",
  "requestId": "550e8400-e29b-41d4-a716-446655440002",
  "timestamp": 1778121300000,
  "request": [
    {
      "uwOrderNo": "OD260406102449381037",
      "opOrderNo": "OP260406102449381037",
      "operator": "OP001",
      "confirmedAt": "2026-05-07T10:35:00+08:00",
      "success": "true"
    }
  ]
}
```

### 10.4 Response Example

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": [
    {
      "uwOrderNo": "OD260406102449381037",
      "opOrderNo": "OP260406102449381037",
      "success": "true"
    }
  ]
}
```

### 10.5 Status After Success

`WF00000005`

## 11. Logical API 3: OP NAV Confirmation

### 11.1 type

`ORDER_NAV_CONFIRM`

### 11.2 Description

OP writes back the NAV, unit, executed amount, and other information for buy orders. UWealth writes transaction details and advances the order to `WF00000016`. `request` is a collection and supports submitting multiple orders at once.

### 11.3 Request Example

```json
{
  "type": "ORDER_NAV_CONFIRM",
  "version": "1.0",
  "requestId": "550e8400-e29b-41d4-a716-446655440003",
  "timestamp": 1778139000000,
  "request": [
    {
      "opPkId": "UTF*260400402",
      "uwOrderNo": "OD260406102449381037",
      "clientCode": "S02005WW",
      "unit": 21346.24,
      "nav": 0.7027,
      "branch": "S51",
      "grossAmount": -15000,
      "netAmount": -15000,
      "mGrossAmount": -15000,
      "mNetAmount": -15000,
      "saleChargeAmount": 0,
      "saleChargeRate": 0,
      "currency": "MYR",
      "currencyRate": 1,
      "fundId": "F0000170SY",
      "fundAmount": -15000,
      "fundMAmount": -15000,
      "type": null,
      "status": 1,
      "ipAddress": "169.254.1.2"
    }
  ]
}
```

### 11.4 Response Example

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": [
    {
      "uwOrderNo": "OD260406102449381037",
      "opOrderNo": "UTF*260400402",
      "success": "true"
    }
  ]
}
```

### 11.5 Status After Success

`WF00000016`

## 12. Logical API 4: OP Unit Confirmation

### 12.1 type

`ORDER_UNIT_CONFIRM`

### 12.2 Description

OP writes back the executed units, NAV, redemption amount, and other information for sell orders. UWealth writes transaction details and advances the order to `WF00000016`. `request` is a collection and supports submitting multiple orders at once.

### 12.3 Request Example

```json
{
  "type": "ORDER_UNIT_CONFIRM",
  "version": "1.0",
  "requestId": "550e8400-e29b-41d4-a716-446655440004",
  "timestamp": 1778139000000,
  "request": [
    {
      "opPkId": "UTF*260400904",
      "uwOrderNo": "OD260408105203588491",
      "clientCode": "L01129WWN",
      "unit": 24925.39,
      "nav": 0.7842,
      "branch": "002",
      "grossAmount": 19546.49,
      "netAmount": 19546.49,
      "mGrossAmount": 19546.49,
      "mNetAmount": 19546.49,
      "saleChargeAmount": 0,
      "saleChargeRate": 0,
      "currency": "MYR",
      "currencyRate": 1,
      "fundId": "F00001J6AB",
      "fundAmount": 0,
      "fundMAmount": 0,
      "type": "S",
      "status": 1,
      "ipAddress": "169.254.1.2"
    }
  ]
}
```

### 12.4 Response Example

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": [
    {
      "uwOrderNo": "OD260408105203588491",
      "opOrderNo": "UTF*260400904",
      "success": "true"
    }
  ]
}
```

### 12.5 Status After Success

`WF00000016`

## 13. Logical API 5: OP COMPLETED

### 13.1 type

`COMPLETED`

### 13.2 Description

Used by OP to write back the final completion status and advance the order to `WF00000010` Complete Transaction. `request` is a collection and supports submitting multiple orders at once.

### 13.3 Request Example

```json
{
  "type": "COMPLETED",
  "version": "1.0",
  "requestId": "550e8400-e29b-41d4-a716-446655440005",
  "timestamp": 1778126400000,
  "request": [
    {
      "orderType": "B",
      "uwOrderNo": "OD260406102449381037",
      "clientCode": "S02005WW",
      "workflowCode": "WF00000010",
      "ipAddress": "169.254.1.2"
    },
    {
      "orderType": "S",
      "uwOrderNo": "OD260408105203588491",
      "clientCode": "L01129WWN",
      "workflowCode": "WF00000010",
      "ipAddress": "169.254.1.2"
    },
    {
      "orderType": "DP",
      "opPkId": "CSH*260400251",
      "uwOrderNo": "OD260410125537104695",
      "clientCode": "C02806WW",
      "branch": "004",
      "netAmount": 29365.7,
      "grossAmount": 30000,
      "mNetAmount": 29365.7,
      "mGrossAmount": 30000,
      "currency": "MYR",
      "currencyRate": "1",
      "status": 1,
      "ipAddress": "169.254.1.2"
    },
    {
      "orderType": "WD",
      "opPkId": "SEC*260400108",
      "uwOrderNo": "OD260410130307112334",
      "clientCode": "K02028WWN",
      "branch": "S51",
      "netAmount": -20000,
      "grossAmount": -20000,
      "mNetAmount": -20000,
      "mGrossAmount": 0,
      "currency": "MYR",
      "currencyRate": "1",
      "status": 1,
      "ipAddress": "169.254.1.2"
    }
  ]
}
```

### 13.4 Response Example

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": [
    {
      "uwOrderNo": "OD260406102449381037",
      "opOrderNo": "UTF*260400402",
      "success": "true"
    }
  ]
}
```

### 13.5 Status After Success

`WF00000010`

## 14. Logical API 6: OP Rejects Orders

### 14.1 type

`ORDER_REJECT`

### 14.2 Description

OP rejects orders, and UWealth updates the orders to a rejected status based on business rules. `request` is a collection and supports submitting multiple orders at once.

### 14.3 Request Example

```json
{
  "type": "ORDER_REJECT",
  "version": "1.0",
  "requestId": "550e8400-e29b-41d4-a716-446655440006",
  "timestamp": 1778122800000,
  "request": [
    {
      "uwOrderNo": "OD251230150042173191",
      "opOrderNo": "OPORD202605070001",
      "reason": "Invalid fund account",
      "operator": "OP001"
    }
  ]
}
```

### 14.4 Response Example

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": [
    {
      "uwOrderNo": "OD251230150042173191",
      "opOrderNo": "OPORD202605070001",
      "success": "true"
    }
  ]
}
```

## 15. Logical API 7: OP Pushes Transactions

### 15.1 type

`OP_TRANSACTION_PUSH`

### 15.2 Description

Used by OP to actively push transactions generated on the OP side to UWealth, such as Dividend, Unit Split, Credit Note, and Interest. These transactions are not generated by the UWealth order pull flow; they are initiated by OP and synchronized to UWealth.

| orderType | Description |
| --- | --- |
| `DV` | Dividend |
| `US` | Unit Split |
| `CN` | Credit Note refund / adjustment |
| `IN` | Interest credit |

The specific `request` fields are to be supplemented. `request` is a collection and supports submitting multiple OP-pushed transactions at once.

### 15.3 Request Example

```json
{
  "type": "OP_TRANSACTION_PUSH",
  "version": "1.0",
  "requestId": "550e8400-e29b-41d4-a716-446655440007",
  "timestamp": 1778126400000,
  "request": [
    {

    }
  ]
}
```

### 15.4 Response Example

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": [
    {
      "uwOrderNo": "OD260507100000000001",
      "opOrderNo": "OP260507100000000001",
      "success": "true"
    }
  ]
}
```

## 16. Idempotency Rules

UWealth performs idempotency checks based on the following fields:

| Field | Description |
| --- | --- |
| `requestId` | Request deduplication identifier. It must be globally unique. UUID is recommended. |
| `type` | Business action |
| `uwOrderNo` | UWealth order number. Participates in validation when present. |
| `opOrderNo` | OP order number. Participates in validation when present. |

UWealth deduplicates by `requestId`. If the same `requestId` already exists, the system responds by skipping duplicate processing and does not execute subsequent business actions.

The idempotency granularity of a batch request is the entire request batch. When the same `requestId` is retried, the same overall processing result for that batch must be returned. Only replaying or compensating part of the records is not allowed.

## 17. Error Code Demo

| code | error | Description |
| --- | --- | --- |
| `0` | `null` | Success |
| `openapi.sign.verify.fail` | Signature verification failed | Signature verification failed |
| `0200203` | OP order number mismatch | OP order number mismatch |
| `0200204` | Invalid workflow status | The current workflow status does not allow this operation |
| `0200205` | Order not found | Order does not exist |
| `0200206` | Duplicate request | Duplicate request |
| `0200207` | Unsupported command type | Unsupported `type` |

## 18. Notes

1. OP integration uses only one fixed URL, but each `type` is treated as an independent logical API.
2. The `request` field must follow different field rules depending on `type`.
3. `type`, `version`, and `requestId` are required.
4. Batch requests must fully succeed or fully fail. If any record fails, the entire request fails and rolls back.
5. The per-record `success` value in a successful response `data` only represents result details within a successful batch. It does not mean partial success is supported.
6. After a transaction status changes, UWealth needs to notify the client. The specific notification method is to be supplemented.
7. When OP pulls pending orders, deposit orders of the FPX type must be excluded. The specific filter field is to be supplemented.
8. Orders such as `B`, `S`, `SW`, and `FS` usually follow the OP pull `WF00000004` mode.
9. OP-pushed transactions such as `DV`, `US`, `CN`, and `IN` require separate field definitions.
10. `DP`, `DN`, and `RSP` are special flows. It is recommended to supplement them later in separate sections.

## 19. Items To Be Supplemented

| Item | Description |
| --- | --- |
| Actual OP fields | Actual `request` fields for each `type` |
| OP error codes | Error codes returned by OP or exposed by UWealth to OP |
| DP deposit rules | Differences among FPX, Cheque, and Online Banking |
| DN debit note rules | Debit Note partial payment, debit date, and status transition rules |
| RSP regular savings plan rules | Three-stage flow for setup, authorization, and execution |
| Notification rules | Rules for notifying client / advisor after status changes |
| Idempotency persistence rules | Unique constraints for requestId, type, and orderNo |
