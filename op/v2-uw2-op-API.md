| **Date** | **Author** | **Change Description** | **Version** |
| --- | --- | --- | --- |
| 2026-07-29 | majie | Corrected the Buy and Sell entry confirmation section titles and command type from `BOOKING_TO_FUND_HOUSE` to `ORDER_ENTRY_CONFIRM` | V2.0 |
| 2026-07-29 | majie | Corrected the cash deposit confirmation command type from `CASH_DEPOSIT_CONFIRM` to `ORDER_ENTRY_CONFIRM` | V2.0 |
| 2026-07-30 | majie | add switch （op json demo） | V2.0 |
| 2026-08-07 | majie | add Buy ,Sell  BOOKING_TO_FUND_HOUSE,  uw  op entry confirm don't update workflowCode | V2.0 |
| 2026-09-29 | majie | ad UPDATE_ORDER_FROM_OP （CN DN DVR DVP TI TO US WFDN ） | V2.0 |
| 2026-10-08 | majie      | add PRS/EPF Buy demo json | V2.0 |
| 2026-10-21 | majie | 1. [update switch OP pull](#switch-op-pull)   workflowCode wf04->wf06 <br />2.[update switch 5.3 UPDATE_WORKFLOW](#switch-update-workflow) add SW wf09<br />3.[update withdrawal 4.1](#withdrawal-4-1) ，New return field added eg： { "bankAccountNo": "8007482524", "bankCode": "CIBBMYKL",} | V2.0 |
| 2026-11-10 | majie | 1. [CLIENT_ONBOARDING - New account opening](#client-onboarding-new)<br />2. [CLIENT_ONBOARDING - Existing client coverage](#client-onboarding-existing)<br />3. [API-update_client_api](#update-client-api)<br />4. [API-get_rsp_client_trust (RSP_ACTIVE_QUERY)](#rsp-active-query)<br />5. [API-get_emandate_record](#get-emandate-record)<br />6. [API-get_rsp_client_trust (RSP_TRUST_QUERY)](#rsp-trust-query)<br />7. [API-insert_rsp_order](#insert-rsp-order)<br />8. [API-insert_rsp_order (reject)](#insert-rsp-order-reject)<br />9. [API-process_fund_info_api](#process-fund-info-api)<br />10. [API-process_fund_price_api](#process-fund-price-api)<br />11. [API-get_pymt_gateway_record](#get-pymt-gateway-record)<br />12. [API-currency_conversion](#currency-conversion)<br />13. [API-auto_withdrawal](#auto-withdrawal) | V2.0 |
| 2026-11-25 | majie | [API-update_client_api](#update-client-api)<br />1. add field drb <br />2.MstClient MstClient2 MstClntPrd2 MstClntFBank this json ignore directly, if null | V2.0 |
| 2026-11-27 | majie | Proposed CR: add the optional `estCompletionDate` to Buy/Sell booking and individual Switch legs in workflow callbacks.<br />1. [Buy (Normal) booking](#buy-normal-booking)<br />2. [Buy (PRS) booking](#buy-prs-booking)<br />3. [Buy (EPF) booking](#buy-epf-booking)<br />4. [Sell booking](#sell-booking)<br />5. [Switch workflow](#switch-update-workflow-request) | V2.0 |
| 2026-12-07 | majie | 1. 7.3 Incorrect title,API-get_active_rsp_record  <br />2. [API-add-bankAccounts](#api-add-bankaccounts)   Real-time updates for client bankAccounts |  |







## Table of Contents

[TOC]

### 1.1 orderType（B） normal

#### 1.OP Pull

dev

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "ORDER_PENDING_QUERY",
  "version": "1.0",
  "requestId": "550e8400-e29b-41d4-a716-446655440001",
  "timestamp": 1778121000000,
  "request": {
    "orderTypes": ["B"],
    "pageSize": 1000
  }
}
```

response

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": {
    "totalCount": 4,
    "page": [
       {
        "uwOrderNo": "OD260728222511198007",
        "orderType": "B",
        "workflowCode": "WF00000004",
        "accountCode": "J00572WWN",
        "clientCode": "J00572WWN",
        "tradeDate": "2026-07-28 22:25:11.198",
        "trnCode": "UP",
        "stockCode": "F00000ZV4P",
        "fundId": "FN00000009",
        "prsOrders": [],
        "amount": 100000,
        "unit": 0,
        "salesChargeRate": 0,
        "salesChargeAmount": 0,
        "otherFee": 0,
        "orderNo": "OD260728222511198007",
        "orderCurr": "MYR",
        "orderExRate": 1,
        "amountSC": 100000,
        "mode": "ONLINE",
        "remark": "",
        "taxAmount": 0
      }
   }
}
```

#### 2.Buy entry confirm

no update workflowCode

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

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


response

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

#### 3. BOOKING_TO_FUND_HOUSE <a id="buy-normal-booking"></a>

update workflow  WF05

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request
```json
{
  "type": "BOOKING_TO_FUND_HOUSE",
  "version": "1.0",
  "requestId": "c9dde5fc-aa6b-4c2e-bb96-8ba6b3dbdebb",
  "timestamp": 1786090747229,
  "request": [
    {
      "uwOrderNo": "OD260807155307985004",
      "orderType": "B",
      "opOrderNo": "OP260807155307985004",
      "estCompletionDate": "2026-08-12",
      "operator": "OP001"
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
      "uwOrderNo": "OD260807155307985004",
      "opOrderNo": "OP260807155307985004",
      "workflowCode": "WF00000005",
      "success": true,
      "code": null,
      "error": null
    }
  ]
}
```




#### 4.Booking confirmation

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "BOOKING_CONFIRMATION",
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

response

```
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

#### 5.Settlement

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```



requset

```json
{
  "type": "SETTLEMENT",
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
      "uwOrderNo": "OD260406102449381037",
      "opOrderNo": "UTF*260400402",
      "success": "true"
    }
  ]
}
```

#### 6.OP Rejects Orders -todo

When OP sends `BOOKING_CONFIRMATION` with `status=0`, UWealth rejects the order and changes the main order's workflow code from `WF00000005` to `WF00000015`.

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "BOOKING_CONFIRMATION",
  "version": "1.0",
  "requestId": "550e8400-e29b-41d4-a716-446655440006",
  "timestamp": 1778139000000,
  "request": [
    {
      "uwOrderNo": "OD260406102449381037",
      "orderType": "B",
      "opOrderNo": "UTF*260400402",
      "ipAddress": "169.254.1.2",
      "status": 0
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
      "uwOrderNo": "OD260406102449381037",
      "opOrderNo": "UTF*260400402",
      "workflowCode": "WF00000015",
      "success": true,
      "code": null,
      "error": null
    }
  ]
}
```

### 1.2 orderType（B） PRS

#### 1.OP Pull

dev

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "ORDER_PENDING_QUERY",
  "version": "1.0",
  "requestId": "lc2ffe6f-b654-481a-8887-49620e604022",
  "timestamp": 1791456120475,
  "request": {
    "orderTypes": [
      "B"
    ],
    "workflowCode": "WF00000004",
    "pageNo": 1,
    "pageSize": 1000
  }
}
```

response

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": {
    "totalCount": 1,
    "page": [
      {
        "uwOrderNo": "OD261008193505699004",
        "orderType": "B",
        "workflowCode": "WF00000004",
        "accountCode": "C00375WP7",
        "clientCode": "C00375WWN",
        "tradeDate": "2026-08-03 19:34:53.791",
        "trnCode": "UP",
        "stockCode": "F00000PYG3",
        "fundId": "FN00000168",
        "amount": 10001,
        "unit": 0,
        "salesChargeRate": 3,
        "salesChargeAmount": 290.61,
        "otherFee": 0,
        "orderNo": "OD261008193505699004",
        "orderCurr": "MYR",
        "orderExRate": 1,
        "amountSC": 10001,
        "mode": "ONLINE",
        "remark": "",
        "taxAmount": 23.25
      }
    ]
  }
}
```

#### 2.Buy entry confirm

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "ORDER_ENTRY_CONFIRM",
  "version": "1.0",
  "requestId": "lc66fe59-79c1-4693-82aa-240232536c55",
  "timestamp": 1791459504359,
  "request": [
    {
      "uwOrderNo": "OD261008193505699004",
      "orderType": "B",
      "opOrderNo": "OP261008193505699004",
      "operator": "OP001"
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
      "uwOrderNo": "OD261008193505699004",
      "opOrderNo": "OP261008193505699004",
      "workflowCode": "WF00000004",
      "success": true,
      "code": null,
      "error": null
    }
  ]
}
```

#### 3. BOOKING_TO_FUND_HOUSE <a id="buy-prs-booking"></a>

update workflow WF05

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "BOOKING_TO_FUND_HOUSE",
  "version": "1.0",
  "requestId": "lc42a2c9-fc34-4184-9466-7f4163e0c627",
  "timestamp": 1791459539243,
  "request": [
    {
      "uwOrderNo": "OD261008193505699004",
      "orderType": "B",
      "opOrderNo": "OP261008193505699004",
      "estCompletionDate": "2026-10-13",
      "operator": "OP001",
      "client_code": "C00375WP7",
      "workflow_code": "WF00000005",
      "ip_address": "169.254.1.2"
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
      "uwOrderNo": "OD261008193505699004",
      "opOrderNo": "OP261008193505699004",
      "workflowCode": "WF00000005",
      "success": true,
      "code": null,
      "error": null
    }
  ]
}
```

#### 4.Booking confirmation

update workflow WF16

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "BOOKING_CONFIRMATION",
  "version": "1.0",
  "requestId": "lce3d23c-106d-47ac-b3ee-a305adff6db1",
  "timestamp": 1791459657811,
  "request": [
    {
      "uwOrderNo": "OD261008193505699004",
      "orderType": "B",
      "opOrderNo": "OP261008193505699004",
      "OP_PK_ID": "OP261008193505699004A",
      "client_code": "C00375WP7",
      "unit": 4505.05,
      "nav": 1.5052,
      "branch": "S51",
      "gross_amount": -7000.7,
      "net_amount": -6781,
      "m_gross_amount": -7000.7,
      "m_net_amount": -6781,
      "sale_charge_amount": 219.7,
      "sale_charge_rate": 0.03,
      "currency": "MYR",
      "currency_rate": 1,
      "fund_id": "FN00000168",
      "fund_amount": -7000.7,
      "fund_m_amount": -7000.7,
      "type": 1,
      "fund_sub_acc": "A",
      "ip_address": "169.254.1.2",
      "status": 1
    },
    {
      "uwOrderNo": "OD261008193505699004",
      "orderType": "B",
      "opOrderNo": "OP261008193505699004",
      "OP_PK_ID": "OP261008193505699004B",
      "client_code": "C00375WP3",
      "unit": 1930.73,
      "nav": 1.5052,
      "branch": "S51",
      "gross_amount": -3000.3,
      "net_amount": -2906.14,
      "m_gross_amount": -3000.3,
      "m_net_amount": -2906.14,
      "sale_charge_amount": 94.16,
      "sale_charge_rate": 0.03,
      "currency": "MYR",
      "currency_rate": 1,
      "fund_id": "FN00000168",
      "fund_amount": -3000.3,
      "fund_m_amount": -3000.3,
      "type": 2,
      "fund_sub_acc": "B",
      "ip_address": "169.254.1.2",
      "status": 1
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
      "uwOrderNo": "OD261008183634539003",
      "opOrderNo": "OP261008183634539003",
      "workflowCode": "WF00000016",
      "success": true,
      "code": null,
      "error": null
    },
    {
      "uwOrderNo": "OD261008183634539003",
      "opOrderNo": "OP261008183634539003",
      "workflowCode": "WF00000016",
      "success": true,
      "code": null,
      "error": null
    }
  ]
}
```

#### 5.Settlement

update workflow WF10

Each request item requires only `uwOrderNo` and `workflowCode`. For the initial settlement, OP sends a single WP7/A notification with the account and IP address. UWealth completes the main order once. OP can then send a separate WP3/B notification. If UWealth receives a duplicate PRS success notification, it logs a warning at `WARN` level and returns success without increasing the holdings or debiting the account again.

The **PRS Optional Notifications** section on the OP order detail page provides three buttons. The order can complete normally without using any of them.

| Button | Sending account | When available |
| --- | --- | --- |
| WF05 second notification | WP7 | After the first successful `BOOKING_TO_FUND_HOUSE` request and before booking confirmation |
| WF05 third notification | WP7 | After the first successful `BOOKING_TO_FUND_HOUSE` request and before booking confirmation |
| WF10 second notification | WP3 | After the first successful settlement |

Each click sends a separate HTTP request. OP records both the request and the response. Using all three buttons brings the totals to three WF05 notifications and two WF10 notifications, including the initial notifications. After a successful send, OP disables that button. A failed send can be retried. Additional notifications leave the main order status and workflow history unchanged. Both additional WF05 requests reuse the UWealth order number, OP order number and account details from step 3. Each uses a new `requestId`.

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "SETTLEMENT",
  "version": "1.0",
  "requestId": "lc310484-b66a-4e02-9b1d-be65d2010899",
  "timestamp": 1791456222425,
  "request": [
    {
      "uwOrderNo": "OD261008183634539003",
      "workflowCode": "WF00000010"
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
      "uwOrderNo": "OD261008183634539003",
      "opOrderNo": "OP261008183634539003",
      "workflowCode": "WF00000010",
      "success": true,
      "code": null,
      "error": null
    }
  ]
}
```

#### 6.OP Rejects Orders -todo

When OP sends `BOOKING_CONFIRMATION` with `status=0`, UWealth rejects the order and changes the main order's workflow code from `WF00000005` to `WF00000015`. For PRS, OP sends a single rejection notification for the main order.

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "BOOKING_CONFIRMATION",
  "version": "1.0",
  "requestId": "550e8400-e29b-41d4-a716-446655440106",
  "timestamp": 1791456201895,
  "request": [
    {
      "uwOrderNo": "OD261008183634539003",
      "orderType": "B",
      "opOrderNo": "OP261008183634539003",
      "ipAddress": "169.254.1.2",
      "status": 0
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
      "uwOrderNo": "OD261008183634539003",
      "opOrderNo": "OP261008183634539003",
      "workflowCode": "WF00000015",
      "success": true,
      "code": null,
      "error": null
    }
  ]
}
```

### 1.3 orderType（B） EPF

#### 1.OP Pull

dev

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "ORDER_PENDING_QUERY",
  "version": "1.0",
  "requestId": "lc5272f7-fc23-4d94-9473-6776b782a407",
  "timestamp": 1791460274828,
  "request": {
    "orderTypes": [
      "B"
    ],
    "workflowCode": "WF00000004",
    "pageNo": 1,
    "pageSize": 1000
  }
}
```

response

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": {
    "totalCount": 1,
    "page": [
      {
        "uwOrderNo": "OD261008175926560002",
        "orderType": "B",
        "workflowCode": "WF00000004",
        "accountCode": "C00375WE",
        "clientCode": "C00375WWN",
        "tradeDate": "2026-08-03 17:59:26.467",
        "trnCode": "UP",
        "stockCode": "F000000AJR",
        "fundId": "FN00000045",
        "amount": 10000,
        "unit": 0,
        "salesChargeRate": 3,
        "salesChargeAmount": 290.58,
        "otherFee": 0,
        "orderNo": "OD261008175926560002",
        "orderCurr": "MYR",
        "orderExRate": 1,
        "amountSC": 10000,
        "mode": "ONLINE",
        "remark": "",
        "taxAmount": 23.25
      }
    ]
  }
}
```

#### 2.Buy entry confirm

The order's `workflowCode` remains `WF00000004`.

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "ORDER_ENTRY_CONFIRM",
  "version": "1.0",
  "requestId": "lcdbfe09-7197-4fb8-a0ee-db3cec95680e",
  "timestamp": 1791460430087,
  "request": [
    {
      "uwOrderNo": "OD261008175926560002",
      "orderType": "B",
      "opOrderNo": "OP261008175926560002",
      "operator": "OP001"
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
      "uwOrderNo": "OD261008175926560002",
      "opOrderNo": "OP261008175926560002",
      "workflowCode": "WF00000004",
      "success": true,
      "code": null,
      "error": null
    }
  ]
}
```

#### 3. BOOKING_TO_FUND_HOUSE <a id="buy-epf-booking"></a>

update workflow WF05

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "BOOKING_TO_FUND_HOUSE",
  "version": "1.0",
  "requestId": "lcb21de9-233c-438a-b4c2-9c26e0450716",
  "timestamp": 1791460435168,
  "request": [
    {
      "uwOrderNo": "OD261008175926560002",
      "orderType": "B",
      "opOrderNo": "OP261008175926560002",
      "estCompletionDate": "2026-10-13",
      "operator": "OP001",
      "client_code": "C00375WE",
      "workflow_code": "WF00000005",
      "ip_address": "169.254.1.2"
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
      "uwOrderNo": "OD261008175926560002",
      "opOrderNo": "OP261008175926560002",
      "workflowCode": "WF00000005",
      "success": true,
      "code": null,
      "error": null
    }
  ]
}
```

#### 4.Booking confirmation

update workflow WF16

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "BOOKING_CONFIRMATION",
  "version": "1.0",
  "requestId": "lcd92f47-eda7-4460-a842-5d8c52c1540c",
  "timestamp": 1791460449217,
  "request": [
    {
      "uwOrderNo": "OD261008175926560002",
      "orderType": "B",
      "opOrderNo": "OP261008175926560002",
      "client_code": "C00375WWN",
      "unit": 8032.77,
      "nav": 1.2449,
      "branch": "S51",
      "gross_amount": -10000,
      "net_amount": -10000,
      "m_gross_amount": -10000,
      "m_net_amount": -10000,
      "sale_charge_amount": 0,
      "sale_charge_rate": 0.03,
      "currency": "MYR",
      "currency_rate": 1,
      "fund_id": "FN00000045",
      "fund_amount": -10000,
      "fund_m_amount": -10000,
      "ip_address": "169.254.1.2",
      "status": 1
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
      "uwOrderNo": "OD261008175926560002",
      "opOrderNo": "OP261008175926560002",
      "workflowCode": "WF00000016",
      "success": true,
      "code": null,
      "error": null
    }
  ]
}
```

#### 5.Settlement

update workflow WF10

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "SETTLEMENT",
  "version": "1.0",
  "requestId": "lc67dc0b-84db-46b4-af27-7057c6bd7a89",
  "timestamp": 1791460453227,
  "request": [
    {
      "uwOrderNo": "OD261008175926560002",
      "workflowCode": "WF00000010"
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
      "uwOrderNo": "OD261008175926560002",
      "opOrderNo": "OP261008175926560002",
      "workflowCode": "WF00000010",
      "success": true,
      "code": null,
      "error": null
    }
  ]
}
```

#### 6.OP Rejects Orders -todo

When OP sends `BOOKING_CONFIRMATION` with `status=0`, UWealth rejects the order and changes the main order's workflow code from `WF00000005` to `WF00000015`.

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "BOOKING_CONFIRMATION",
  "version": "1.0",
  "requestId": "550e8400-e29b-41d4-a716-446655440206",
  "timestamp": 1791460453227,
  "request": [
    {
      "uwOrderNo": "OD261008175926560002",
      "orderType": "B",
      "opOrderNo": "OP261008175926560002",
      "ipAddress": "169.254.1.2",
      "status": 0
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
      "uwOrderNo": "OD261008175926560002",
      "opOrderNo": "OP261008175926560002",
      "workflowCode": "WF00000015",
      "success": true,
      "code": null,
      "error": null
    }
  ]
}
```

### 2.OrderType（DP）cheque/OB

#### 1.OP Pull

dev

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```



request

```json
{
  "type": "ORDER_PENDING_QUERY",
  "version": "1.0",
  "requestId": "550e8400-e29b-41d4-a716-446655440001",
  "timestamp": 1778121000000,
  "request": {
    "orderTypes": ["DP"],
    "pageSize": 1000
  }
}
```

response

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": {
    "totalCount": 4,
    "page": [
     {
        "uwOrderNo": "OD260703153407074006",
        "orderType": "DP",
        "workflowCode": "WF00000004",
        "accountCode": "A00001WW",
        "depositDate": "2026-07-03 15:34:07.075",
        "depositMethod": "105",
        "bankAccount": "-",
        "currency": "CNY",
        "amount": 10000,
        "salesChargeRate": 0,
        "salesChargeAmount": 0,
        "otherFee": 0,
        "orderNo": "OD260703153407074006",
        "taxAmount": 0,
        "supDoc": [
          {
            "url": "\\\\10.10.20.100\\storage\\osd\\RECEIPT\\2026\\07\\ff8cc1cd7ad44bd097a1c16a16539071.png",
            "originalFileName": "Snipaste_2026-06-04_18-17-04.png"
          }
   }
}
```

#### 2.cash_deposit_confirm

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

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

response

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

#### 3.settle

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "COMPLETED",
  "version": "1.0",
  "requestId": "550e8400-e29b-41d4-a716-446655440005",
  "timestamp": 1778126400000,
  "request": [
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
      "uwOrderNo": "OD260406102449381037",
      "opOrderNo": "UTF*260400402",
      "success": "true"
    }
  ]
}
```

### 3.OrderType(S)sell

#### 1.OP Pull

dev

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```



request

```json
{
  "type": "ORDER_PENDING_QUERY",
  "version": "1.0",
  "requestId": "550e8400-e29b-41d4-a716-446655440011",
  "timestamp": 1778121000000,
  "request": {
    "orderTypes": ["S"],
    "pageSize": 1000
  }
}
```

response

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": {
    "totalCount": 1,
    "page": [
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
      }
    ]
  }
}
```

#### 2.Sell entry confirm

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "ORDER_ENTRY_CONFIRM",
  "version": "1.0",
  "requestId": "550e8400-e29b-41d4-a716-446655440012",
  "timestamp": 1778121300000,
  "request": [
    {
      "uwOrderNo": "OD260408105203588491",
      "opOrderNo": "OP260408105203588491",
      "operator": "OP001",
      "confirmedAt": "2026-05-07T10:35:00+08:00",
      "success": "true"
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
      "uwOrderNo": "OD260408105203588491",
      "opOrderNo": "OP260408105203588491",
      "success": "true"
    }
  ]
}
```

#### 3.BOOKING_TO_FUND_HOUSE <a id="sell-booking"></a>

update workflow  WF05

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "BOOKING_TO_FUND_HOUSE",
  "version": "1.0",
  "requestId": "90b9f853-6cbb-4940-939a-98fab7ca4658",
  "timestamp": 1786094930097,
  "request": [
    {
      "uwOrderNo": "OD260721015459682002",
      "orderType": "S",
      "opOrderNo": "OP260721015459682002",
      "estCompletionDate": "2026-08-12",
      "operator": "OP001"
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
      "uwOrderNo": "OD260721015459682002",
      "opOrderNo": "OP260721015459682002",
      "workflowCode": "WF00000005",
      "success": true,
      "code": null,
      "error": null
    }
  ]
}
```



#### 4.Unit confirmation

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "ORDER_UNIT_CONFIRM",
  "version": "1.0",
  "requestId": "550e8400-e29b-41d4-a716-446655440013",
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

response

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

#### 5.Settlement

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "SETTLEMENT",
  "version": "1.0",
  "requestId": "550e8400-e29b-41d4-a716-446655440014",
  "timestamp": 1778126400000,
  "request": [
    {
      "orderType": "S",
      "uwOrderNo": "OD260408105203588491",
      "clientCode": "L01129WWN",
      "workflowCode": "WF00000010",
      "ipAddress": "169.254.1.2"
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
      "uwOrderNo": "OD260408105203588491",
      "opOrderNo": "UTF*260400904",
      "success": "true"
    }
  ]
}
```

#### 6.OP Rejects Orders

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "ORDER_REJECT",
  "version": "1.0",
  "requestId": "550e8400-e29b-41d4-a716-446655440015",
  "timestamp": 1778122800000,
  "request": [
    {
      "uwOrderNo": "OD260408105203588491",
      "opOrderNo": "OP260408105203588491",
      "reason": "Invalid redemption request",
      "operator": "OP001"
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
      "uwOrderNo": "OD260408105203588491",
      "opOrderNo": "OP260408105203588491",
      "success": "true"
    }
  ]
}
```

### 4.OrderType(WD)withdraw


#### 1.OP Pull

dev

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```



request

```json
{
  "type": "ORDER_PENDING_QUERY",
  "version": "1.0",
  "requestId": "550e8400-e29b-41d4-a716-446655440021",
  "timestamp": 1778121000000,
  "request": {
    "orderTypes": ["WD"],
    "pageSize": 1000
  }
}
```

response <a id="withdrawal-4-1"></a>

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": {
    "totalCount": 1,
    "page": [
      {
        "uwOrderNo": "OD260410130307112334",
        "orderType": "WD",
        "bankAccountNo": "8007482524",
        "bankCode": "CIBBMYKL",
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

#### 2.Withdraw entry confirm

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "ORDER_ENTRY_CONFIRM",
  "version": "1.0",
  "requestId": "550e8400-e29b-41d4-a716-446655440022",
  "timestamp": 1778121300000,
  "request": [
    {
      "uwOrderNo": "OD260410130307112334",
      "opOrderNo": "OP260410130307112334",
      "operator": "OP001",
      "confirmedAt": "2026-05-07T10:35:00+08:00",
      "success": "true"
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
      "uwOrderNo": "OD260410130307112334",
      "opOrderNo": "OP260410130307112334",
      "success": "true"
    }
  ]
}
```

#### 3.settle

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "COMPLETED",
  "version": "1.0",
  "requestId": "550e8400-e29b-41d4-a716-446655440023",
  "timestamp": 1778126400000,
  "request": [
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

response

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": [
    {
      "uwOrderNo": "OD260410130307112334",
      "opOrderNo": "SEC*260400108",
      "success": "true"
    }
  ]
}
```

#### 4.OP Rejects Orders

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "ORDER_REJECT",
  "version": "1.0",
  "requestId": "550e8400-e29b-41d4-a716-446655440024",
  "timestamp": 1778122800000,
  "request": [
    {
      "uwOrderNo": "OD260410130307112334",
      "opOrderNo": "OP260410130307112334",
      "reason": "Invalid withdrawal request",
      "operator": "OP001"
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
      "uwOrderNo": "OD260410130307112334",
      "opOrderNo": "OP260410130307112334",
      "success": "true"
    }
  ]
}
```

### 5.OrderType（SW） switch

#### 1.OP pull

dev

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "ORDER_PENDING_QUERY",
  "version": "1.0",
  "requestId": "aa10aef4-cebf-4cdc-947e-2b74f53ae8e8",
  "timestamp": 1785735229787,
  "request": {
    "orderTypes": [
      "SW"
    ],
    "workflowCode": "WF00000006",
    "pageNo": 1,
    "pageSize": 1000
  }
}
```

response: <a id="switch-op-pull"></a>

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": {
    "totalCount": 1,
    "page": [
      {
        "uwOrderNo": "OD260803103631160003",
        "orderType": "SW",
        "workflowCode": "WF00000006",
        "accountCode": "C00375WWN",
        "clientCode": "C00375WWN",
        "branch": "S51       ",
        "tradeDate": "2026-08-03 10:36:31.133",
        "SwitchType": "1",
        "SellDetail": "F00000PYG2,675.36,SO260803103631185005",
        "BuyDetail": "F00000PYG1,100.00,SO260803103631188006",
        "OrderGrpNo": "OD260803103631160003",
        "mode": "ONLINE"
      }
    ]
  }
}
```

#### 2.Switch entry confirm

dev

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "ORDER_ENTRY_CONFIRM",
  "version": "1.0",
  "requestId": "8afc56fc-cca7-4beb-a61b-38e47570c6f8",
  "timestamp": 1785735234639,
  "request": [
    {
      "uwOrderNo": "OD260803103631160003",
      "legs": [
        {
          "switchOrderNo": "SO260803103631185005",
          "opSwitchOrderNo": "OP260803103631185005"
        },
        {
          "switchOrderNo": "SO260803103631188006",
          "opSwitchOrderNo": "OP260803103631188006"
        }
      ],
      "success": true,
      "opOrderNo": "OP260803103631160003",
      "operator": "OP001"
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
      "uwOrderNo": "OD260803103631160003",
      "opOrderNo": "OP260803103631160003",
      "workflowCode": "WF00000006",
      "success": true,
      "code": null,
      "error": null,
      "legs": [
        {
          "switchOrderNo": "SO260803103631185005",
          "opSwitchOrderNo": "OP260803103631185005",
          "workflowCode": "WF00000006",
          "code": null,
          "error": null,
          "success": true
        },
        {
          "switchOrderNo": "SO260803103631188006",
          "opSwitchOrderNo": "OP260803103631188006",
          "workflowCode": "WF00000008",
          "code": null,
          "error": null,
          "success": true
        }
      ]
    }
  ]
}
```


#### 3.SW UPDATE_WORKFLOW <a id="switch-update-workflow-request"></a>

Each leg can supply its own optional `estCompletionDate` (YYYY-MM-DD). Use `uwOrderNo` for the leg and `uwOrderGrpNo` for the shared Switch order.

dev

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "UPDATE_WORKFLOW",
  "version": "1.0",
  "requestId": "a745a59e-e285-4744-b08f-8fb09d50274b",
  "timestamp": 1785735238044,
  "request": [
    {
      "workflowCode": "WF00000007",
      "uwOrderNo": "SO260803103631185005",
      "orderType": "SW",
      "estCompletionDate": "2026-08-07",
      "operator": "OP001",
      "uwOrderGrpNo": "OD260803103631160003",
      "opOrderNo": "OP260803103631185005"
    },
    {
      "workflowCode": "WF00000009",
      "uwOrderNo": "SO260803103631188006",
      "orderType": "SW",
      "estCompletionDate": "2026-08-12",
      "operator": "OP001",
      "uwOrderGrpNo": "OD260803103631160003",
      "opOrderNo": "OP260803103631188006"
    }
  ]
}
```

response <a id="switch-update-workflow"></a>

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": [
    {
      "uwOrderNo": "SO260803103631185005",
      "opOrderNo": "OP260803103631185005",
      "uwOrderGrpNo": "OD260803103631160003",
      "opOrderGrpNo": "OP260803103631160003",
      "workflowCode": "WF00000007",
      "success": true,
      "code": null,
      "error": null
    },
   {
      "uwOrderNo": "SO260803103631188006",
      "opOrderNo": "OP260803103631188006",
      "uwOrderGrpNo": "OD260803103631160003",
      "opOrderGrpNo": "OP260803103631160003",
      "workflowCode": "WF00000009",
      "success": true,
      "code": null,
      "error": null
    }
  ]
}
```



#### 4.SW_ORDER_UNIT_CONFIRM -sell

dev

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "SW_ORDER_UNIT_CONFIRM",
  "version": "1.0",
  "requestId": "84aa6ed7-4883-4b8a-a75e-95e78cb2e97f",
  "timestamp": 1785735243092,
  "request": [
    {
      "nav": 1.3139,
      "unit": 675.36,
      "grossAmount": 887.36,
      "netAmount": 887.36,
      "amount": 887.36,
      "uwOrderNo": "SO260803103631185005",
      "orderType": "SW",
      "operator": "OP001",
      "uwOrderGrpNo": "OD260803103631160003",
      "opPkId": "OP260803103631185005",
      "clientCode": "C00375WWN",
      "branch": "S51       ",
      "switchOutFundId": "F00000PYG2",
      "type": "1",
      "status": 1
    }
  ]
}
```



response

```
{
  "code": "0",
  "error": null,
  "success": true,
  "data": [
    {
      "uwOrderNo": "SO260803103631185005",
      "opOrderNo": "OP260803103631185005",
      "uwOrderGrpNo": "OD260803103631160003",
      "opOrderGrpNo": "OP260803103631160003",
      "workflowCode": "WF00000017",
      "success": true,
      "code": null,
      "error": null
    }
  ]
}
```



#### 5.SW_AMOUNT_CONFIRM- buy

```json
{
  "type": "SW_AMOUNT_CONFIRM",
  "version": "1.0",
  "requestId": "c1fab7b9-331d-401a-bef7-59c9e9912d06",
  "timestamp": 1785735248818,
  "request": [
    {
      "nav": 1.3747,
      "unit": 645.493562,
      "grossAmount": 887.36,
      "netAmount": 887.36,
      "amount": 887.36,
      "uwOrderNo": "SO260803103631188006",
      "orderType": "SW",
      "operator": "OP001",
      "uwOrderGrpNo": "OD260803103631160003",
      "opPkId": "OP260803103631188006",
      "clientCode": "C00375WWN",
      "branch": "S51       ",
      "switchInFundId": "FN00000167",
      "type": 1,
      "status": 1,
      "ip_address": "169.254.1.2"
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
      "uwOrderNo": "SO260803103631188006",
      "opOrderNo": "OP260803103631188006",
      "uwOrderGrpNo": "OD260803103631160003",
      "opOrderGrpNo": "OP260803103631160003",
      "workflowCode": "WF00000018",
      "success": true,
      "code": null,
      "error": null
    }
  ]
}
```



#### 7.SETTLEMENT

dev

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "SETTLEMENT",
  "version": "1.0",
  "requestId": "e009089b-7434-4960-ad78-b845d24aba49",
  "timestamp": 1785735245744,
  "request": [
    {
      "uwOrderNo": "SO260803103631185005",
      "orderType": "SW",
      "operator": "OP001",
      "uwOrderGrpNo": "OD260803103631160003",
      "opOrderNo": "OP260803103631185005"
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
      "uwOrderNo": "SO260803103631185005",
      "opOrderNo": "OP260803103631185005",
      "uwOrderGrpNo": "OD260803103631160003",
      "opOrderGrpNo": "OP260803103631160003",
      "workflowCode": "WF00000010",
      "success": true,
      "code": null,
      "error": null
    }
  ]
}
```

### 6.UPDATE_ORDER_FROM_OP

#### 1.CN - Credit note

dev

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "UPDATE_ORDER_FROM_OP",
  "version": "1.0",
  "requestId": "doc-op-01",
  "timestamp": 1790680796849,
  "request": [
    {
      "OP_PK_ID": "BND*260400007",
      "UW_order_no": "OD260929191956849001",
      "client_code": "C00375WWN",
      "BFECode": "A03AI",
      "branch": "019",
      "fund_id": "XS2703950233",
      "fund_currency": "SGD",
      "nav": 0,
      "net_amount": 274801.37,
      "m_net_amount": 854357.46,
      "unit": 0,
      "currency": "SGD",
      "currency_rate": 0.321646831778707,
      "m_currency_rate": 0.321646831778707,
      "remark": "BS : ",
      "type": "CN",
      "workflow_code": "WF00000010",
      "ref_no": "",
      "dividend_date": null,
      "ip_address": "169.254.1.2"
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
      "type": "CN",
      "orderType": "CN",
      "orderNo": "OD260929191956849001",
      "clientCode": "C00375WWN",
      "workflowCode": "WF00000010",
      "status": "POSTED",
      "holding": "NOT_APPLICABLE",
      "cash": {
        "status": "POSTED",
        "trustNo": "TR220707230004943587",
        "trustItemNo": "TI260929191957276021",
        "grossDelta": 274801.37,
        "netDelta": 274801.37,
        "baseGrossDelta": 854357.46,
        "baseNetDelta": 854357.46,
        "allocations": []
      }
    }
  ]
}
```

#### 2.DN - Debit note

dev

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "UPDATE_ORDER_FROM_OP",
  "version": "1.0",
  "requestId": "doc-op-02",
  "timestamp": 1790680813817,
  "request": [
    {
      "OP_PK_ID": "STM*260401526X",
      "UW_order_no": "OD260929192013816001",
      "client_code": "C00375WWN",
      "BFECode": "PTT006",
      "branch": "S52",
      "fund_id": "CUR*MYR*USD*MBBEMYKL",
      "fund_currency": "MYR",
      "nav": 0,
      "net_amount": 108915,
      "m_net_amount": 108915,
      "unit": 0,
      "currency": "MYR",
      "currency_rate": 3.975,
      "m_currency_rate": 1,
      "remark": "FRX: SP",
      "type": "DN",
      "workflow_code": "WF00000010",
      "ref_no": "",
      "dividend_date": null,
      "ip_address": "169.254.1.2"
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
      "type": "DN",
      "orderType": "DN",
      "orderNo": "OD260929192013816001",
      "clientCode": "C00375WWN",
      "workflowCode": "WF00000010",
      "status": "POSTED",
      "holding": "NOT_APPLICABLE",
      "cash": {
        "status": "POSTED",
        "trustNo": "TR260625195244140010",
        "trustItemNo": "TI260929192014216026",
        "grossDelta": -108915,
        "netDelta": -108915,
        "baseGrossDelta": 0,
        "baseNetDelta": 0,
        "allocations": [
          {
            "sourceTrustItemNo": "TI260910164444669003",
            "grossAmount": 108915,
            "netAmount": 108915,
            "baseGrossAmount": 0,
            "baseNetAmount": 0
          }
        ]
      }
    }
  ]
}
```

#### 3.DVR - Dividend reinvestment（ignore）

dev

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "UPDATE_ORDER_FROM_OP",
  "version": "1.0",
  "requestId": "doc-op-03",
  "timestamp": 1790680832998,
  "request": [
    {
      "OP_PK_ID": "UTF*260401849",
      "UW_order_no": "OD260929192032998001",
      "client_code": "C00375WWN",
      "BFECode": "B0200",
      "branch": "004",
      "fund_id": "F000000AGD",
      "fund_currency": "MYR",
      "nav": 1,
      "net_amount": 4.8,
      "m_net_amount": 4.8,
      "unit": 4.8,
      "currency": "MYR",
      "currency_rate": 1,
      "m_currency_rate": 1,
      "remark": "",
      "type": "DVR",
      "workflow_code": "WF00000010",
      "ref_no": "",
      "dividend_date": "20260331",
      "ip_address": "169.254.1.2"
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
      "type": "DVR",
      "orderType": "DV",
      "orderNo": "OD260929192032998001",
      "clientCode": "C00375WWN",
      "workflowCode": "WF00000010",
      "status": "POSTED",
      "holding": "UPDATED",
      "cash": null
    }
  ]
}
```

#### 4.DVP - Dividend payout（ignore）

dev

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "UPDATE_ORDER_FROM_OP",
  "version": "1.0",
  "requestId": "doc-op-04",
  "timestamp": 1790680850960,
  "request": [
    {
      "OP_PK_ID": "UTF*250700677",
      "UW_order_no": "OD260929192050959001",
      "client_code": "C00375WWN",
      "BFECode": "BSK009",
      "branch": "S51",
      "fund_id": "F00001CXDU",
      "fund_currency": "MYR",
      "nav": 0.115,
      "net_amount": 11165.05,
      "m_net_amount": 11165.05,
      "unit": 0,
      "currency": "MYR",
      "currency_rate": 1,
      "m_currency_rate": 1,
      "remark": "",
      "type": "DVP",
      "workflow_code": "WF00000010",
      "ref_no": "",
      "dividend_date": "20250605",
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
      "type": "DVP",
      "orderType": "DV",
      "orderNo": "OD260929192050959001",
      "clientCode": "C00375WWN",
      "workflowCode": "WF00000010",
      "status": "POSTED",
      "holding": "NOT_APPLICABLE",
      "cash": {
        "status": "POSTED",
        "trustNo": "TR260625195244140010",
        "trustItemNo": "TI260929192051357031",
        "grossDelta": 11165.05,
        "netDelta": 11165.05,
        "baseGrossDelta": 11165.05,
        "baseNetDelta": 11165.05,
        "allocations": []
      }
    }
  ]
}
```

#### 5.TI - Transfer in

dev

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "UPDATE_ORDER_FROM_OP",
  "version": "1.0",
  "requestId": "doc-op-05",
  "timestamp": 1790680874564,
  "request": [
    {
      "OP_PK_ID": "UTF*260400933",
      "UW_order_no": "OD260929192114564001",
      "client_code": "C00375WWN",
      "BFECode": "A07AD",
      "branch": "011",
      "fund_id": "F00000X4J6",
      "fund_currency": "USD",
      "nav": 1.6056,
      "net_amount": 1162.44,
      "m_net_amount": 4644.41,
      "unit": 723.99,
      "currency": "MYR",
      "currency_rate": 0.250287831006,
      "m_currency_rate": 0.250287831005656,
      "remark": "Transfer in from HSBC - C33633WWN",
      "type": "TI",
      "workflow_code": "WF00000010",
      "ref_no": null,
      "dividend_date": "20260406",
      "ip_address": "169.254.1.2"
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
      "type": "TI",
      "orderType": "TI",
      "orderNo": "OD260929192114564001",
      "clientCode": "C00375WWN",
      "workflowCode": "WF00000010",
      "status": "POSTED",
      "holding": "UPDATED",
      "cash": null
    }
  ]
}
```

#### 6.TO - Transfer out

dev

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "UPDATE_ORDER_FROM_OP",
  "version": "1.0",
  "requestId": "doc-op-06",
  "timestamp": 1790680891231,
  "request": [
    {
      "OP_PK_ID": "UTF*260400488",
      "UW_order_no": "OD260929192131230001",
      "client_code": "C00375WWN",
      "BFECode": "A13AB",
      "branch": "002",
      "fund_id": "F00001J6AB",
      "fund_currency": "MYR",
      "nav": 1.4082,
      "net_amount": 50000.28,
      "m_net_amount": 50000.28,
      "unit": 35506.52,
      "currency": "MYR",
      "currency_rate": 1,
      "m_currency_rate": 1,
      "remark": "TRANSFER FROM T00649WWN TO J02169WWN",
      "type": "TO",
      "workflow_code": "WF00000010",
      "ref_no": null,
      "dividend_date": "20260407",
      "ip_address": "169.254.1.2"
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
      "type": "TO",
      "orderType": "TO",
      "orderNo": "OD260929192131230001",
      "clientCode": "C00375WWN",
      "workflowCode": "WF00000010",
      "status": "POSTED",
      "holding": "UPDATED",
      "cash": null
    }
  ]
}
```

#### 7.US - Unit split

dev

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "UPDATE_ORDER_FROM_OP",
  "version": "1.0",
  "requestId": "doc-op-07",
  "timestamp": 1790680909579,
  "request": [
    {
      "OP_PK_ID": "UTF*251103540",
      "UW_order_no": "OD260929192149579001",
      "client_code": "C00375WWN",
      "BFECode": "PPG017",
      "branch": "S52",
      "fund_id": "F00000MM9Q",
      "fund_currency": "MYR",
      "nav": 0.5545,
      "net_amount": 0,
      "m_net_amount": 0,
      "unit": 12643.38,
      "currency": "MYR",
      "currency_rate": 1,
      "m_currency_rate": 1,
      "remark": "",
      "type": "US",
      "workflow_code": "WF00000010",
      "ref_no": "",
      "dividend_date": null,
      "ip_address": "169.254.1.2"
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
      "type": "US",
      "orderType": "US",
      "orderNo": "OD260929192149579001",
      "clientCode": "C00375WWN",
      "workflowCode": "WF00000010",
      "status": "POSTED",
      "holding": "UPDATED",
      "cash": null
    }
  ]
}
```

#### 8.WFDN - Invoice creation（ignore）

dev

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "UPDATE_ORDER_FROM_OP",
  "version": "1.0",
  "requestId": "doc-op-08",
  "timestamp": 1790680953779,
  "request": [
    {
      "OP_PK_ID": "LOCAL-WFDN-FINAL-1",
      "UW_order_no": "OD260929192200000001",
      "client_code": "C00375WWN",
      "BFECode": "BPJ111",
      "branch": "001",
      "fund_id": "",
      "fund_currency": "MYR",
      "nav": 0,
      "net_amount": 100,
      "m_net_amount": 100,
      "unit": 0,
      "currency": "MYR",
      "currency_rate": 1,
      "m_currency_rate": 1,
      "remark": "LOCAL constructed WFDN acceptance",
      "type": "WFDN",
      "workflow_code": "WF00000002",
      "ref_no": "OPTEST260929WF3",
      "dividend_date": null,
      "ip_address": "127.0.0.1"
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
      "type": "WFDN",
      "orderType": "DN",
      "orderNo": "OD260929192200000001",
      "clientCode": "C00375WWN",
      "workflowCode": "WF00000002",
      "status": "CREATED_UNPAID",
      "holding": "NOT_APPLICABLE",
      "cash": null
    }
  ]
}
```

### 7.v1 api update v2

#### 7.1 CLIENT_ONBOARDING (New account opening) <a id="client-onboarding-new"></a>

// New account opening

dev 

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
	"type": "CLIENT_ONBOARDING",
	"version": "1.0",
	"requestId": "op-v1-508046-20261111",
	"timestamp": "1794379759936",
	"request": 
		[{
			"onboarding_mail": {
				"client_code": "P02160",
				"branch": "S51",
				"client_name": "PHUA YNG SHING",
				"client_email": "edmond.uwealth@gmail.com",
				"new_ic": "981124-56-5494",
				"old_ic": "",
				"dob": "19981124",
				"client_tel": "0172997412",
				"non_uwealth_clnt": 1,
				"client_type": "01",
				"is_wrap": 0,
				"client_wrap_code": "",
				"client_non_wrap_code": "",
				"bfe_code": "BBC005",
				"bfe_name": "Tang Zhen Han",
				"bfe_email": "edmond.uwealth@gmail.com\r\n",
				"SAF_data": "[]",
				"is_bond": 0
			},
			"MstClient": {
				"code": "P02160",
				"client_name": "PHUA YNG SHING",
				"new_ic": "981124-56-5494",
				"old_ic": "",
				"email": "edmond.uwealth@gmail.com",
				"mobile": "0172997412",
				"dob": "1998-11-24T00:00:00",
				"addr1": "",
				"addr2": "",
				"addr3": "",
				"addr4": "",
				"addr5": "",
				"postcode": "53300",
				"state": "",
				"city": "",
				"country": "MY",
				"clnt_type": "01",
				"si": 0,
				"risk_profile": "",
				"OP_ip": ""
			},
			"MstClient2": {
				"Code": "P02160",
				"RiskStatus": "Low"
			},
			"MstClntPrd2": [
				{
					"code": "P02160",
					"acct_no": "WO",
					"prod_code": "WO",
					"client_code": "P02160WO",
					"branch": "S51",
					"BFECode": "BBC005",
					"date_open": "2026-04-10T18:54:26.777",
					"wrap_code": "",
					"e_bank": "",
					"e_bank_acc": "",
					"auto_deduct": 0
				}
			],
			"MstClntFBank": [],
			"MstJointAcct": []
		}]

}
```

response

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": [{
    "clientCode": "P02160"
  }]
}
```

#### 7.1 CLIENT_ONBOARDING (Existing clientcoverage ) <a id="client-onboarding-existing"></a>

dev

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "CLIENT_ONBOARDING",
  "version": "1.0",
  "requestId": "op-v1-508046-20261111",
  "timestamp": "1794379759936",
  "request": [{
    "onboarding_mail": {
      "client_code": "N02035",
      "branch": "011",
      "client_name": "NG LAI FONG",
      "client_email": "jnlaifong@hotmail.com",
      "new_ic": "560621-10-6576",
      "old_ic": "",
      "dob": "19560621",
      "client_tel": "60198622548",
      "non_uwealth_clnt": 0,
      "client_type": "01",
      "is_wrap": 1,
      "client_wrap_code": "N02035WW",
      "client_non_wrap_code": "N02035WWN",
      "bfe_code": "A07AD",
      "bfe_name": "Yap Hon Loong",
      "bfe_email": "allenyap@uobkayhian.com",
      "SAF_data": "[{\"qQuestionId\":601,\"qSelectionId\":52,\"AnswerValue\":\"High-Net-Worth Individual: An individual whose total net joint assets with his or her spouse or child, exceeding RM3 million or its equivalent in foreign currencies, provided that the net value of the primary residence^ of the individual with his or her spouse or child contribute not more than RM1 million of the total net assets.\\r\\n^”Net value of primary residence” means a value after deducting any outstanding amounts in respect of any credit facility that is secured for the primary residence from the estimated fair market value of the primary residence.\",\"Score\":0},{\"qQuestionId\":701,\"qSelectionId\":1,\"AnswerValue\":\"\",\"Score\":1},{\"qQuestionId\":702,\"qSelectionId\":3,\"AnswerValue\":\"\",\"Score\":3},{\"qQuestionId\":703,\"qSelectionId\":4,\"AnswerValue\":\"\",\"Score\":4},{\"qQuestionId\":704,\"qSelectionId\":4,\"AnswerValue\":\"\",\"Score\":4},{\"qQuestionId\":705,\"qSelectionId\":4,\"AnswerValue\":\"\",\"Score\":4},{\"qQuestionId\":706,\"qSelectionId\":3,\"AnswerValue\":\"\",\"Score\":3},{\"qQuestionId\":707,\"qSelectionId\":3,\"AnswerValue\":\"\",\"Score\":3},{\"qQuestionId\":708,\"qSelectionId\":4,\"AnswerValue\":\"\",\"Score\":4},{\"qQuestionId\":709,\"qSelectionId\":4,\"AnswerValue\":\"\",\"Score\":4},{\"qQuestionId\":710,\"qSelectionId\":3,\"AnswerValue\":\"\",\"Score\":3}]",
      "is_bond": 1
    },
    "MstClient": {
      "code": "N02035",
      "client_name": "NG LAI FONG",
      "new_ic": "560621-10-6576",
      "old_ic": "",
      "email": "jnlaifong@hotmail.com",
      "mobile": "60198622548",
      "dob": "1956-06-21T00:00:00",
      "addr1": "",
      "addr2": "",
      "addr3": "",
      "addr4": "",
      "addr5": "",
      "postcode": "88300",
      "state": "Sabah",
      "city": "",
      "country": "MY",
      "clnt_type": "01",
      "si": 1,
      "risk_profile": "3",
      "OP_ip": ""
    },
    "MstClient2": {
      "Code": "N02035",
      "RiskStatus": "Low"
    },
    "MstClntPrd2": [
      {
        "code": "N02035",
        "acct_no": "WW",
        "prod_code": "WW",
        "client_code": "N02035WW",
        "branch": "011",
        "BFECode": "A07AD",
        "date_open": "2026-04-10T18:21:49.433",
        "wrap_code": "WP00000200",
        "e_bank": "HBMBMYKL",
        "e_bank_acc": "392602033888",
        "auto_deduct": 1
      },
      {
        "code": "N02035",
        "acct_no": "WWN",
        "prod_code": "WWN",
        "client_code": "N02035WWN",
        "branch": "011",
        "BFECode": "A07AD",
        "date_open": "2026-04-10T18:21:49.433",
        "wrap_code": "",
        "e_bank": "HBMBMYKL",
        "e_bank_acc": "392602033888",
        "auto_deduct": 0
      }
    ],
    "MstClntFBank": [],
    "MstJointAcct": []
  }]
}
```

response

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": [{
    "clientCode": "N02035"
  }]
}
```



#### 7.2 API-update_client_api  <a id="update-client-api"></a>

dev 

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "CLIENT_UPDATE",
  "version": "1.0",
  "requestId": "op-v1-client-other-update-20261111",
  "timestamp": "1794379759936",
  "request": [{
    "client": "A00001",
    "MstClient": {  //ignore
      "code": "A00001",
      "client_name": "ANG CHIEN MEI",
      "new_ic": "840310-14-5232",
      "old_ic": "",
      "email": "angchienmei@yahoo.com",
      "mobile": "60123881235",
      "dob": "1984-03-10T00:00:00",
      "addr1": "45 JALAN SP 3 TAMAN SRI PUTRA",
      "addr2": "",
      "addr3": "",
      "addr4": "",
      "addr5": "",
      "postcode": "47000",
      "state": "SEL",
      "city": "SUNGAI BULOH",
      "country": "MY",
      "clnt_type": "01",
      "si": 0,
      "risk_profile": "2",
      "OP_ip": "10.10.30.212"
    },
    "MstClient2": {  //ignore
      "Code": "A00001",
      "RiskStatus": "LOW",
      "OP_ip": "10.10.30.212"
    },
    "MstClntPrd2": [  //ignore
      {
        "code": "A00001",
        "acct_no": "WW",
        "prod_code": "WW",
        "client_code": "A00001WW",
        "branch": "S51",
        "BFECode": "BSB002",
        "date_open": "2020-04-27T00:00:00",
        "wrap_code": "WP00000015",
        "e_bank": "HBMBMYKL",
        "e_bank_acc": "357028844108",
        "auto_deduct": 1,
        "OP_ip": "10.10.30.212"
      }
    ],
    "MstClntFBank": [  //ignore
      {
        "client": "A00001WW",
        "client_name": "Principal Asset Management Berhad - Client Trust Account",
        "currency": "AUD",
        "bank_code": "CIBBMYKL",
        "bank_subcode": "",
        "bank_name": "CIMB BANK BERHAD",
        "bank_acc": "860559641250",
        "bank_addr1": "18th Floor Menara CIMB Jalan Stesen Sent",
        "bank_addr2": "ral 2 Kuala Lumpur Sentral 50470 Kuala L",
        "bank_addr3": "umpur",
        "bank_addr4": "",
        "bank_addr5": "",
        "int_bank_code": "",
        "int_bank_name": "",
        "int_bank_acc": "",
        "OP_ip": "10.10.30.212"
      }
    ],
    "TempObj": {
      "si": 0,
      "OP_ip": "10.10.30.212",
       "drb": 0
    }
  }]
}
```

response

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": [{
    "clientCode": "A00001"
  }]
}
```

#### 7.3 API-get_active_rsp_record <a id="rsp-active-query"></a>

dev

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "RSP_ACTIVE_QUERY",
  "version": "1.0",
  "requestId": "op-v1-get_active_rsp_record-20261111",
  "timestamp": "1794379759936",
  "request": [{

  }]
}
```

response

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": [{
    "totalCount": 410,
    "page": [
      {
        "rsp_no": "RP210519114152453778",
        "rsp_type": "F",
        "client_code": "C00220WWN",
        "fund_id": "F000000ANK",
        "fund_curr_code": "MYR",
        "payment_curr_code": "MYR",
        "failed_payment_count": 0,
        "renew_count": 39,
        "date_renewed": "2026-05-18 14:50:40.000",
        "client_bank_no": "CB210519112518318525",
        "rsp_amt": "100.00",
        "rsp_charge_percentage": null,
        "rsp_charge_amount": null,
        "dividend_instruction": "R",
        "completion_date": "2021-08-18 11:56:57.043"
      },
      {
        "rsp_no": "RP210603091905909317",
        "rsp_type": "F",
        "client_code": "J00019WW",
        "fund_id": "F000000AJQ",
        "fund_curr_code": "MYR",
        "payment_curr_code": "MYR",
        "failed_payment_count": 0,
        "renew_count": 59,
        "date_renewed": "2026-05-18 14:50:40.000",
        "client_bank_no": "CB210602095843579513",
        "rsp_amt": "110.00",
        "rsp_charge_percentage": "3.00",
        "rsp_charge_amount": "3.20",
        "dividend_instruction": "R",
        "completion_date": "2026-01-21 10:16:20.370"
      }
    ]
  }]
}
```



#### 7.4 API-get_emandate_record <a id="get-emandate-record"></a>

dev

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "RSP_MANDATE_QUERY",
  "version": "1.0",
  "requestId": "op-v1-get_emandate_record-20261111",
  "timestamp": "1794379759936",
  "request": [{

  }]
}
```

response

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": [{
    "totalCount": 520,
    "page": [
      {
        "client_bank_no": "CB210503084241290358",
        "client_code": "T00006WW",
        "fpx_bank_code": "MB2U0227",
        "email": "joetiong.uwealth@gmail.com",
        "max_limit": "200.00",
        "frequency_type": "MT",
        "max_frequency": 1,
        "payment_no": "PY210503084423597206"
      },
      {
        "client_bank_no": "CB210503172157637357",
        "client_code": "T00006WW",
        "fpx_bank_code": "MB2U0227",
        "email": "joetiong.uwealth@gmail.com",
        "max_limit": "100.00",
        "frequency_type": "MT",
        "max_frequency": 1,
        "payment_no": "PY210503172132960130"
      }
    ]
  }]
}
```



#### 7.5 API-get_rsp_client_trust   <a id="rsp-trust-query"></a>

dev

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "RSP_TRUST_QUERY",
  "version": "1.0",
  "requestId": "op-v1-get_rsp_client_trust-20261111",
  "timestamp": "1794379759936",
  "request": [{

  }]
}
```

response

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": [{
    "totalCount": 633,
    "page": [
      {
        "client_code": "A00031WWN",
        "branch": "017",
        "trust_no": "TR210326140656080434",
        "currency": "MYR"
      },
      {
        "client_code": "A00033WWN",
        "branch": "S51",
        "trust_no": "TR210316122109849940",
        "currency": "MYR"
      }
    ]
  }]
}
```



#### 7.6 API-insert_rsp_order   <a id="insert-rsp-order"></a>

dev

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "RSP_EXECUTION_RESULT",
  "version": "1.0",
  "requestId": "op-v1-488675-20261111",
  "timestamp": "1794379759936",
  "request": [{
    "rsp_no": "RP210912174005887579",
    "TrnOrder": [
      {
        "order_no": "OD260316125700051009",
        "order_grouping": "OG260316125700051009",
        "fund_id": null,
        "client_code": "C00278WW",
        "branch": "S53",
        "BFECode": "JJB035",
        "BFESubCode": null,
        "order_type": "DP",
        "order_date": "2026-03-12 00:00:00",
        "submission_date": null,
        "portfolio_code": null,
        "payment_mode_code": "",
        "payment_curr_code": "MYR",
        "fund_curr_code": null,
        "unit": null,
        "amount": -100,
        "nav": null,
        "total_charges": 2.12,
        "net_amount": -97.88,
        "curr_rate": 1,
        "f_amount": -100,
        "f_nav": null,
        "f_total_charges": 2.12,
        "f_net_amount": -97.88,
        "m_curr_rate": 1,
        "m_amount": -100,
        "m_nav": 0,
        "m_total_charges": 2.12,
        "m_net_amount": -97.88,
        "bank_code": null,
        "bank_subcode": null,
        "cheque_no": null,
        "cheque_type": "FP",
        "cheque_date": null,
        "dividend_instruction": null,
        "workflow_code": "WF00000010",
        "confirmation_date": null,
        "settlement_date": null,
        "cooling_off_date": null,
        "contract_no": null,
        "rsp_no": "RP210912174005887579",
        "OP_ip": "169.254.1.2",
        "payment_no": null,
        "order_remark": null,
        "cob_subm_id": null,
        "op_order_no": null
      },
      {
        "order_no": "OD260316125700071907",
        "order_grouping": "OG260316125700071907",
        "fund_id": "F000013CFU",
        "client_code": "C00278WW",
        "branch": "S53",
        "BFECode": "JJB035",
        "BFESubCode": null,
        "order_type": "B",
        "order_date": "2026-03-12 00:00:00",
        "submission_date": null,
        "portfolio_code": null,
        "payment_mode_code": "",
        "payment_curr_code": "MYR",
        "fund_curr_code": "MYR",
        "unit": null,
        "amount": 100,
        "nav": null,
        "total_charges": 2.12,
        "net_amount": 97.88,
        "curr_rate": 1,
        "f_amount": 100,
        "f_nav": null,
        "f_total_charges": 2.12,
        "f_net_amount": 97.88,
        "m_curr_rate": 1,
        "m_amount": 100,
        "m_nav": 0,
        "m_total_charges": 2.12,
        "m_net_amount": 97.88,
        "bank_code": null,
        "bank_subcode": null,
        "cheque_no": null,
        "cheque_type": null,
        "cheque_date": null,
        "dividend_instruction": "R",
        "workflow_code": "WF00000004",
        "confirmation_date": null,
        "settlement_date": null,
        "cooling_off_date": null,
        "contract_no": null,
        "rsp_no": "RP210912174005887579",
        "OP_ip": "169.254.1.2",
        "payment_no": null,
        "order_remark": null,
        "cob_subm_id": null,
        "op_order_no": null
      }
    ],
    "TrnOrdCharges": [
      {
        "charge_no": "OC260316125700051009",
        "charge_type": "S",
        "order_no": "OD260316125700051009",
        "percentage": 2,
        "amount": 2.12,
        "f_amount": 2.12,
        "m_amount": 2.12,
        "sst_amount": 0.16,
        "f_sst_amount": 0.16,
        "m_sst_amount": 0.16,
        "OP_ip": "169.254.1.2"
      },
      {
        "charge_no": "OC260316125700071907",
        "charge_type": "S",
        "order_no": "OD260316125700071907",
        "percentage": 0,
        "amount": 2.12,
        "f_amount": 2.12,
        "m_amount": 2.12,
        "sst_amount": 0.16,
        "f_sst_amount": 0.16,
        "m_sst_amount": 0.16,
        "OP_ip": "169.254.1.2"
      }
    ],
    "TrnOrderPayment": {
      "order_no": "OD260316125700071907",
      "trust_item_no": "TI260316125700096310",
      "workflow_code": "WF00000004",
      "amount": 100,
      "net_amount": 97.88,
      "sales_charge": 2.12,
      "OP_ip": "169.254.1.2"
    },
    "TrnTrustItem": {
      "trust_item_no": "TI260316125700096310",
      "trust_no": "TR210912224406447350",
      "trust_date": "2026-03-12 00:00:00",
      "gross_amount": -100,
      "os_gross_amount": -100,
      "nett_amount": -97.88,
      "os_nett_amount": -97.88,
      "m_gross_amount": -100,
      "m_os_gross_amount": -100,
      "m_nett_amount": -97.88,
      "m_os_nett_amount": -97.88,
      "currency": "MYR",
      "curr_rate": 1,
      "trust_item_type": "DP",
      "order_no": "OD260316125700051009",
      "contract_no": "",
      "trust_remark": "",
      "OP_ip": "169.254.1.2"
    },
    "TrnTrustItemCart": {
      "trust_item_no": "TI260316125700096310",
      "trust_no": "TR210912224406447350",
      "trust_date": "2026-03-12 00:00:00",
      "gross_amount": -100,
      "os_gross_amount": 0,
      "nett_amount": -97.88,
      "os_nett_amount": 0,
      "m_gross_amount": -100,
      "m_os_gross_amount": 0,
      "m_nett_amount": -97.88,
      "m_os_nett_amount": 0,
      "currency": "MYR",
      "curr_rate": 1,
      "trust_item_type": "DP",
      "order_no": "OD260316125700051009",
      "contract_no": "",
      "trust_remark": "",
      "OP_ip": "169.254.1.2"
    },
    "TrnTrustItemDetail": {
      "trust_item_detail_no": "TD260316125700051009",
      "trust_item_no": "TI260316125700096310",
      "receipt_no": null,
      "contract_no": "",
      "branch": "S53",
      "receipt_date": "2026-03-12 00:00:00",
      "receipt_amount": 100,
      "m_receipt_amount": 100,
      "remark": "",
      "OP_ip": "169.254.1.2"
    },
    "TrnRSP": {
      "rsp_no": "RP210912174005887579",
      "failed_payment_count": 0,
      "renew_count": 54,
      "date_renewed": "2026-03-16 12:37:12",
      "rsp_status": "A",
      "OP_ip": "169.254.1.2"
    }
  }]
}
```

response

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": [{
    "rspNo": "RP210912174005887579",
    "orders": [
      {
        "uwOrderNo": "OD260316125700051009",
        "success": true
      },
      {
        "uwOrderNo": "OD260316125700071907",
        "success": true
      }
    ]
  }]
}
```



#### 7.6 API-insert_rsp_order  (reject ) <a id="insert-rsp-order-reject"></a>

dev

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "RSP_EXECUTION_RESULT",
  "version": "1.0",
  "requestId": "op-v1-488686-20261111",
  "timestamp": "1794379759936",
  "request": [{
    "rsp_no": "RP240329170344126473",
    "TrnRSP": {
      "rsp_no": "RP240329170344126473",
      "failed_payment_count": 1,
      "renew_count": 22,
      "date_renewed": "2026-02-16 09:34:33",
      "rsp_status": "A",
      "OP_ip": "169.254.1.2"
    },
    "rejection_order": {
      "client_code": "L00383WW",
      "client_name": "LEE MUN KEAT",
      "client_email": "leemk@leeflowerfarm.com.my",
      "bfe_code": "AIP013",
      "bfe_name": "Oh Teik Oon",
      "bfe_email": "teikoon.oh@gmail.com",
      "rsp_no": "RP240329170344126473",
      "rsp_type": "F",
      "fund_name": "AmDynamic Allocator",
      "payment_curr_code": "MYR",
      "rsp_amount": 1000,
      "OP_ip": "169.254.1.2"
    }
  }]
}
```

response

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": [{
    "rspNo": "RP240329170344126473",
    "orders": []
  }]
}
```

#### 7.7 API-process_fund_info_api <a id="process-fund-info-api"></a>

dev 

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "FUND_INFO_UPSERT",
  "version": "1.0",
  "requestId": "op-v1-506736-20261111",
  "timestamp": "1794379759936",
  "request": [{
    "fund_id": "F00001PX1C",
    "fundInfo": {
      "action": "UPD",
      "fund_name": "United Money Market Fund Class KC",
      "active_status": "1",
      "OP_ip": "169.254.1.2",
      "trustee_name": "N/A",
      "fund_category": "M",
      "epf_approval": "False",
      "shariah_compliant": "0",
      "prs_indicator": "False",
      "subscription_processing_days": 0,
      "redemption_processing_days": 1,
      "cooling_off_days": 0,
      "date_close": "3000-01-01T00:00:00",
      "date_maturity": "3000-01-01T00:00:00",
      "div_instruction": "R",
      "intra_avail": "True",
      "wholesales": "0",
      "exit_fee_from": 0,
      "exit_fee_to": 0,
      "cut_off_time": "0001-01-01T00:00:00"
    },
    "fundCharges": [
      {
        "charges_type": "FC00000002",
        "charges_perc": 0.01,
        "charges_amt": 0,
        "OP_ip": "169.254.1.2"
      }
    ],
    "fundHoliday": null,
    "fundInvestment": null,
    "fundPrice": null
  }]
}
```

response

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": [{
    "fund_id": "F00001PX1C"
  }]
}
```



#### 7.8 API-process_fund_price_api <a id="process-fund-price-api"></a>

dev 

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "FUND_NAV_UPSERT",
  "version": "1.0",
  "requestId": "op-v1-507405-20261111",
  "timestamp": "1794379759936",
  "request": [{
    "fund_id": "FN00003074",
    "fund_price": 0.5682,
    "dealing_date": "2026-04-09T00:00:00",
    "OP_ip": "169.254.1.2"
  }]
}
```

response

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": [{
    "fund_id": "FN00003074",
    "dealing_date": "2026-04-09"
  }]
}
```





#### 7.9 API-get_pymt_gateway_record  <a id="get-pymt-gateway-record"></a>



dev 

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "RSP_PAYMENT_CONTEXT_QUERY",
  "version": "1.0",
  "requestId": "op-v1-get_pymt_gateway_record-20261111",
  "timestamp": "1794379759936",
  "request": [{}]
}
```

response

```json
{
  "code": "0",
  "error": null,
  "success": true,
  "data": [{
    "ADmessage": [
      {
        "payment_no": "PY210502185738324382",
        "reference_no": "CB210502185803636106",
        "message_content": "||MB2U0227|sedek.uwealth@gmail.com|01,60166669751,1,MT,020521,|870308045029,1|||01|AD|RSP|01|EX00011052|PY210502185738324382|SE00043255|CB210502185803636106|20210502185738|30000.00|MYR|7.0",
        "message_type": "AD"
      }
    ],
    "vvMapping": [
      {
        "payment_gateway_bank_code": "ABB0233",
        "beneficial_bank_code": "PHBMMYKL"
      },
      {
        "payment_gateway_bank_code": "ABMB0212",
        "beneficial_bank_code": "MFBBMYKL"
      }
    ]
  }]
}
```

#### 7.10 API-currency_conversion <a id="currency-conversion"></a>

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

#### 7.11  API-auto_withdrawal  <a id="auto-withdrawal"></a>

dev

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "AUTO_WITHDRAWAL",
  "version": "1.0",
  "requestId": "doc-op-auto-withdrawal-synthetic-01",
  "timestamp": "1793592000000",
  "request": [{
    "OP_PK_ID": "DEV*260100115",
    "UW_order_no": "OD260106195406004502",
    "client_code": "L00922WWN",
    "BFECode": "A07AB",
    "branch": "011",
    "fund_id": "XS3223766000",
    "fund_currency": "USD",
    "nav": 0,
    "net_amount": 200,
    "m_net_amount": 802.86,
    "unit": 0,
    "currency": "USD",
    "currency_rate": 0.249109433774,
    "m_currency_rate": 0.249109433774257,
    "remark": "DI : Derivative Coupon Event - DEV*251100211|DVT*251100",
    "type": "CN",
    "workflow_code": "WF00000010",
    "ref_no": "",
    "dividend_date": null,
    "ip_address": "169.254.1.2"
}]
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
      "UW_order_no": "OD260106195406004502"
    }
  ]
}
```

#### 7.12 API-add-bankAccounts <a id="api-add-bankaccounts"></a>

dev

```http
POST http://113.31.110.251:42157/openapi/fund/op/commands
```

request

```json
{
  "type": "CLIENT_BANK_ACCOUNT",
  "version": "1.0",
  "requestId": "op-bank-account-20261210-003",
  "timestamp": "1796868000000",
  "request": [
    {
      "clientCode": "M02060WWN",
      "bankAccounts": [
        {
          "accountHolder": "M & A VALUE PARTNERS ASSET MANAGEMENT MALAYSIA SDN. BHD.",
          "currency": "SGD",
          "bankCode": "CIBBMYKL",
          "bankSubcode": "",
          "bankName": "CIMB BANK BERHAD",
          "bankAcc": "1160379001",
          "bankAddr1": "18th Floor Menara CIMB Jalan Stesen Sent",
          "bankAddr2": "ral 2 Kuala Lumpur Sentral 50470 Kuala L",
          "bankAddr3": "umpur",
          "bankAddr4": "",
          "bankAddr5": "",
          "intBankCode": "",
          "intBankName": "",
          "intBankAcc": ""
        },
        {
          "accountHolder": "M & A VALUE PARTNERS ASSET MANAGEMENT MALAYSIA SDN. BHD.",
          "currency": "USD",
          "bankCode": "CIBBMYKL",
          "bankSubcode": "",
          "bankName": "CIMB BANK BERHAD",
          "bankAcc": "1060379028",
          "bankAddr1": "18th Floor Menara CIMB Jalan Stesen Sent",
          "bankAddr2": "ral 2 Kuala Lumpur Sentral 50470 Kuala L",
          "bankAddr3": "umpur",
          "bankAddr4": "",
          "bankAddr5": "",
          "intBankCode": "",
          "intBankName": "",
          "intBankAcc": ""
        }
      ]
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
      "clientCode": "M02060WWN",
      "bankAccounts": [
        {
          "bankCode": "CIBBMYKL",
          "currency": "SGD",
          "bankAcc": "1160379001"
        },
        {
          "bankCode": "CIBBMYKL",
          "currency": "USD",
          "bankAcc": "1060379028"
        }
      ]
    }
  ]
}
```



#### 
