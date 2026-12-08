# CloudTax ERP（待测系统）

企业大财务与税务工作台演示系统（Flask + 原生前端），用于接口自动化、UI 自动化及 Jenkins + Docker CI/CD 实战。

- 模块：财务总览、记账凭证（借贷平衡/审批流）、发票管理（Decimal 算税/认证/一键生凭证/红冲）、增值税申报
- 默认测试账号：`13800138000` / `test123456`
- 本地启动：`docker build -t cloudtax-erp:latest . && docker compose up -d`，访问 http://127.0.0.1:5001
