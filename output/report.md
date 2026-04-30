# Regression Test Agent Report

## Features
- **auth**: 用户登录后需要支持短信验证码二次校验，降低弱密码带来的账号风险。
- **orders**: 订单列表需要支持按订单状态和下单时间范围筛选，提升客服定位效率。
- **refunds**: 退款审核页增加驳回原因必填校验，避免审核记录缺失。

## Risks
- [medium] auth: 需求场景需要覆盖: 用户输入正确账号密码后，系统发送 6 位验证码。
- [high] auth: 需求场景需要覆盖: 验证码错误时，系统提示错误且不允许登录。
- [medium] auth: 需求场景需要覆盖: 同一验证码 5 分钟内有效，过期后必须重新获取。
- [medium] orders: 需求场景需要覆盖: 状态筛选支持待支付、已支付、已取消。
- [medium] orders: 需求场景需要覆盖: 时间范围最大允许查询最近 90 天。
- [medium] orders: 需求场景需要覆盖: 无结果时需要展示空状态提示。
- [medium] refunds: 需求场景需要覆盖: 审核驳回时必须填写原因。
- [medium] refunds: 需求场景需要覆盖: 提交后需要记录操作人和时间。
- [high] auth: 历史缺陷回归: 短信验证码过期后仍可登录 / 根因: 验证码过期时间未参与校验
- [high] orders: 历史缺陷回归: 订单筛选跨月查询返回为空 / 根因: 时间范围查询条件拼接错误
- [medium] refunds: 历史缺陷回归: 退款驳回未记录操作时间 / 根因: 审计字段未回填
- [medium] auth: 接口字段与状态码需要校验: POST /api/auth/login
- [medium] auth: 接口字段与状态码需要校验: POST /api/auth/verify-otp
- [medium] orders: 接口字段与状态码需要校验: GET /api/orders
- [medium] refunds: 接口字段与状态码需要校验: POST /api/refunds/review

## Selected Regression Suite
- TC-001 | auth | auth 正向功能验证 | functional
- TC-002 | auth | auth 边界与异常处理 | boundary
- TC-003 | auth | auth 接口回归校验 | regression
- TC-004 | orders | orders 正向功能验证 | functional
- TC-005 | orders | orders 边界与异常处理 | boundary
- TC-006 | orders | orders 接口回归校验 | regression
- TC-009 | refunds | refunds 接口回归校验 | regression

## Execution Results
- TC-001 | passed | 主流程验证通过。
- TC-002 | failed | 异常输入下出现提示文案不一致，需补充统一错误码。
- TC-003 | passed | 核心接口状态码与响应字段检查通过。
- TC-004 | passed | 主流程验证通过。
- TC-005 | failed | 异常输入下出现提示文案不一致，需补充统一错误码。
- TC-006 | passed | 核心接口状态码与响应字段检查通过。
- TC-009 | passed | 核心接口状态码与响应字段检查通过。
