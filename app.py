import os
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
app.json.ensure_ascii = False

VALID_PHONE = os.getenv("API_USER_PHONE", "13800138000")
VALID_PWD = os.getenv("API_USER_PWD", "test123456")
VALID_TOKEN = "demo-token-2026"

COMPANIES = {
    "c1": {"id": "c1", "name": "北京华盛科技有限公司", "tax_type": "一般纳税人", "tax_id": "91110108MA018888XX"},
    "c2": {"id": "c2", "name": "上海智联贸易有限公司", "tax_type": "小规模纳税人", "tax_id": "91310115MA026666YY"},
}

SUBJECTS = [
    "1001 库存现金",
    "1002 银行存款",
    "1122 应收账款",
    "2202 应付账款",
    "222101 应交税费-应交增值税(进项税额)",
    "222102 应交税费-应交增值税(销项税额)",
    "6001 主营业务收入",
    "6401 主营业务成本",
    "6602 管理费用",
]


def to_money(val):
    if isinstance(val, bool) or val is None or str(val).strip() == "":
        raise ValueError("金额不能为空")
    try:
        d = Decimal(str(val).strip())
    except InvalidOperation as exc:
        raise ValueError("金额格式不正确") from exc
    if not d.is_finite():
        raise ValueError("金额非法")
    return d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def fmt_num(d):
    return float(d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


VOUCHERS = [
    {
        "id": 1,
        "company_id": "c1",
        "period": "2026-12",
        "voucher_no": "记-0001",
        "voucher_type": "记",
        "date": "2026-12-02",
        "summary": "收到星辰集团软件服务款",
        "status": "已过账",
        "creator": "李敏",
        "auditor": "王强",
        "entries": [
            {"summary": "收软件服务费", "subject": "1002 银行存款", "debit": 106000.00, "credit": 0.00},
            {"summary": "确认技术服务收入", "subject": "6001 主营业务收入", "debit": 0.00, "credit": 100000.00},
            {"summary": "计提销项税额(6%)", "subject": "222102 应交税费-应交增值税(销项税额)", "debit": 0.00, "credit": 6000.00},
        ],
        "total_debit": 106000.00,
        "total_credit": 106000.00,
    },
    {
        "id": 2,
        "company_id": "c1",
        "period": "2026-12",
        "voucher_no": "记-0002",
        "voucher_type": "记",
        "date": "2026-12-04",
        "summary": "采购阿里云服务器资源",
        "status": "已审核",
        "creator": "李敏",
        "auditor": "王强",
        "entries": [
            {"summary": "云服务器年费", "subject": "6602 管理费用", "debit": 30000.00, "credit": 0.00},
            {"summary": "进项税额(6%)", "subject": "222101 应交税费-应交增值税(进项税额)", "debit": 1800.00, "credit": 0.00},
            {"summary": "银行转账支付", "subject": "1002 银行存款", "debit": 0.00, "credit": 31800.00},
        ],
        "total_debit": 31800.00,
        "total_credit": 31800.00,
    },
    {
        "id": 3,
        "company_id": "c1",
        "period": "2026-12",
        "voucher_no": "记-0003",
        "voucher_type": "记",
        "date": "2026-12-06",
        "summary": "报销研发部差旅费",
        "status": "草稿",
        "creator": "张婷",
        "auditor": "",
        "entries": [
            {"summary": "研发部出差交通住宿", "subject": "6602 管理费用", "debit": 4280.50, "credit": 0.00},
            {"summary": "银行代付报销", "subject": "1002 银行存款", "debit": 0.00, "credit": 4280.50},
        ],
        "total_debit": 4280.50,
        "total_credit": 4280.50,
    },
    {
        "id": 4,
        "company_id": "c2",
        "period": "2026-12",
        "voucher_no": "记-0001",
        "voucher_type": "记",
        "date": "2026-12-03",
        "summary": "销售办公耗材一批",
        "status": "草稿",
        "creator": "陈晨",
        "auditor": "",
        "entries": [
            {"summary": "应收货款", "subject": "1122 应收账款", "debit": 50500.00, "credit": 0.00},
            {"summary": "确认销售收入", "subject": "6001 主营业务收入", "debit": 0.00, "credit": 50000.00},
            {"summary": "应交增值税(1%)", "subject": "222102 应交税费-应交增值税(销项税额)", "debit": 0.00, "credit": 500.00},
        ],
        "total_debit": 50500.00,
        "total_credit": 50500.00,
    },
]
NEXT_VOUCHER_ID = 5

INVOICES = [
    {
        "id": 101,
        "company_id": "c1",
        "period": "2026-12",
        "invoice_no": "2611200000018801",
        "direction": "output",
        "invoice_type": "数电专票",
        "counterparty": "星辰信息集团有限公司",
        "date": "2026-12-02",
        "amount": 100000.00,
        "tax_rate": 0.06,
        "tax": 6000.00,
        "total": 106000.00,
        "status": "已开具",
        "voucher_no": "记-0001",
    },
    {
        "id": 102,
        "company_id": "c1",
        "period": "2026-12",
        "invoice_no": "2611200000018802",
        "direction": "output",
        "invoice_type": "数电专票",
        "counterparty": "远航制造股份有限公司",
        "date": "2026-12-05",
        "amount": 80000.00,
        "tax_rate": 0.13,
        "tax": 10400.00,
        "total": 90400.00,
        "status": "已开具",
        "voucher_no": "",
    },
    {
        "id": 103,
        "company_id": "c1",
        "period": "2026-12",
        "invoice_no": "2633100000094510",
        "direction": "input",
        "invoice_type": "数电专票",
        "counterparty": "阿里云计算有限公司",
        "date": "2026-12-04",
        "amount": 30000.00,
        "tax_rate": 0.06,
        "tax": 1800.00,
        "total": 31800.00,
        "status": "已认证",
        "voucher_no": "记-0002",
    },
    {
        "id": 104,
        "company_id": "c1",
        "period": "2026-12",
        "invoice_no": "2644030000077231",
        "direction": "input",
        "invoice_type": "数电专票",
        "counterparty": "深圳精工硬件有限公司",
        "date": "2026-12-07",
        "amount": 50000.00,
        "tax_rate": 0.13,
        "tax": 6500.00,
        "total": 56500.00,
        "status": "待认证",
        "voucher_no": "",
    },
    {
        "id": 105,
        "company_id": "c2",
        "period": "2026-12",
        "invoice_no": "2631000000051120",
        "direction": "output",
        "invoice_type": "数电普票",
        "counterparty": "苏州博雅文化传媒有限公司",
        "date": "2026-12-03",
        "amount": 50000.00,
        "tax_rate": 0.01,
        "tax": 500.00,
        "total": 50500.00,
        "status": "已开具",
        "voucher_no": "记-0001",
    },
]
NEXT_INVOICE_ID = 106

TAX_DECLARATIONS = {}

LEGACY_PRODUCTS = [
    {"id": 1, "name": "机械键盘", "price": 299},
    {"id": 2, "name": "无线鼠标", "price": 129},
]
LEGACY_ORDERS = {}
NEXT_LEGACY_ORDER_ID = 1001


def is_authorized():
    return request.headers.get("Authorization") == f"Bearer {VALID_TOKEN}"


def next_voucher_no(company_id, period, vtype):
    count = sum(
        1 for v in VOUCHERS
        if v["company_id"] == company_id and v["period"] == period and v["voucher_type"] == vtype
    )
    return f"{vtype}-{count + 1:04d}"


def build_tax_summary(company_id, period):
    comp = COMPANIES.get(company_id, COMPANIES["c1"])
    invs = [i for i in INVOICES if i["company_id"] == company_id and i["period"] == period]
    vchs = [v for v in VOUCHERS if v["company_id"] == company_id and v["period"] == period]

    out_amt = Decimal("0.00")
    out_tax = Decimal("0.00")
    in_tax_cert = Decimal("0.00")
    in_tax_wait = Decimal("0.00")

    for inv in invs:
        if inv["status"] == "已红冲":
            continue
        if inv["direction"] == "output":
            out_amt += to_money(inv["amount"])
            out_tax += to_money(inv["tax"])
        else:
            if inv["status"] == "已认证":
                in_tax_cert += to_money(inv["tax"])
            elif inv["status"] == "待认证":
                in_tax_wait += to_money(inv["tax"])

    diff = out_tax - in_tax_cert
    vat_payable = diff if diff > 0 else Decimal("0.00")
    vat_credit = (-diff) if diff < 0 else Decimal("0.00")
    urban_tax = (vat_payable * Decimal("0.07")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    edu_tax = (vat_payable * Decimal("0.03")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    local_edu_tax = (vat_payable * Decimal("0.02")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    total_tax = vat_payable + urban_tax + edu_tax + local_edu_tax
    tax_burden = (
        (vat_payable / out_amt * Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if out_amt > 0 else Decimal("0.00")
    )

    key = f"{company_id}:{period}"
    declared = TAX_DECLARATIONS.get(key)
    return {
        "company": comp,
        "period": period,
        "output_amount": fmt_num(out_amt),
        "output_tax": fmt_num(out_tax),
        "input_tax_certified": fmt_num(in_tax_cert),
        "input_tax_pending": fmt_num(in_tax_wait),
        "vat_payable": fmt_num(vat_payable),
        "vat_credit": fmt_num(vat_credit),
        "urban_tax": fmt_num(urban_tax),
        "edu_tax": fmt_num(edu_tax),
        "local_edu_tax": fmt_num(local_edu_tax),
        "total_tax": fmt_num(total_tax),
        "tax_burden_rate": fmt_num(tax_burden),
        "voucher_total": len(vchs),
        "voucher_draft": sum(1 for v in vchs if v["status"] == "草稿"),
        "invoice_total": len(invs),
        "invoice_pending_cert": sum(1 for i in invs if i["direction"] == "input" and i["status"] == "待认证"),
        "declared": bool(declared),
        "receipt_no": declared["receipt_no"] if declared else "",
        "declared_at": declared["declared_at"] if declared else "",
    }


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": "cloudtax-erp"})


@app.post("/api/login")
def login():
    body = request.get_json(silent=True) or {}
    if body.get("phone") == VALID_PHONE and body.get("password") == VALID_PWD:
        return jsonify({
            "code": 0,
            "msg": "ok",
            "token": VALID_TOKEN,
            "phone": VALID_PHONE,
            "user_name": "财务主管",
        })
    return jsonify({"code": 401, "msg": "手机号或密码错误"}), 401


@app.get("/api/meta")
def get_meta():
    return jsonify({"code": 0, "companies": list(COMPANIES.values()), "subjects": SUBJECTS})


@app.get("/api/vouchers")
def list_vouchers():
    company_id = request.args.get("company", "c1")
    period = request.args.get("period", "2026-12")
    status = (request.args.get("status") or "").strip()
    q = (request.args.get("q") or "").strip().lower()
    items = [v for v in VOUCHERS if v["company_id"] == company_id and v["period"] == period]
    if status and status != "all":
        items = [v for v in items if v["status"] == status]
    if q:
        items = [v for v in items if q in v["voucher_no"].lower() or q in v["summary"].lower()]
    return jsonify({"code": 0, "items": list(reversed(items))})


@app.post("/api/vouchers")
def create_voucher():
    global NEXT_VOUCHER_ID
    if not is_authorized():
        return jsonify({"code": 401, "msg": "请先登录后再新增凭证"}), 401

    body = request.get_json(silent=True) or {}
    company_id = body.get("company_id", "c1")
    period = body.get("period", "2026-12")
    vtype = body.get("voucher_type", "记")
    vdate = body.get("date") or str(date.today())
    raw_entries = body.get("entries") or []

    if company_id not in COMPANIES:
        return jsonify({"code": 400, "msg": "账套不存在"}), 400
    if vtype not in ("记", "收", "付", "转"):
        return jsonify({"code": 400, "msg": "凭证字不合法"}), 400
    if len(raw_entries) < 2:
        return jsonify({"code": 400, "msg": "记账凭证至少需要 2 条分录"}), 400

    parsed = []
    debit_sum = Decimal("0.00")
    credit_sum = Decimal("0.00")
    for idx, row in enumerate(raw_entries, start=1):
        subj = (row.get("subject") or "").strip()
        summ = (row.get("summary") or "").strip()
        if not subj:
            return jsonify({"code": 400, "msg": f"第 {idx} 行未选择会计科目"}), 400
        try:
            debit = to_money(row.get("debit", 0) or 0)
            credit = to_money(row.get("credit", 0) or 0)
        except ValueError as err:
            return jsonify({"code": 400, "msg": f"第 {idx} 行{err}"}), 400
        if debit < 0 or credit < 0:
            return jsonify({"code": 400, "msg": f"第 {idx} 行金额不能为负数"}), 400
        if debit > 0 and credit > 0:
            return jsonify({"code": 400, "msg": f"第 {idx} 行不能同时填写借方和贷方金额"}), 400
        if debit == 0 and credit == 0:
            return jsonify({"code": 400, "msg": f"第 {idx} 行借贷金额不能同时为 0"}), 400
        debit_sum += debit
        credit_sum += credit
        parsed.append({
            "summary": summ or (body.get("summary") or "手工记账"),
            "subject": subj,
            "debit": fmt_num(debit),
            "credit": fmt_num(credit),
        })

    if debit_sum == 0:
        return jsonify({"code": 400, "msg": "凭证合计金额必须大于 0"}), 400
    if debit_sum != credit_sum:
        diff = abs(debit_sum - credit_sum)
        return jsonify({"code": 400, "msg": f"借贷不平衡！借方 {debit_sum:.2f}，贷方 {credit_sum:.2f}，差额 {diff:.2f}"}), 400

    voucher = {
        "id": NEXT_VOUCHER_ID,
        "company_id": company_id,
        "period": period,
        "voucher_no": next_voucher_no(company_id, period, vtype),
        "voucher_type": vtype,
        "date": vdate,
        "summary": (body.get("summary") or parsed[0]["summary"]).strip(),
        "status": "草稿",
        "creator": "财务主管",
        "auditor": "",
        "entries": parsed,
        "total_debit": fmt_num(debit_sum),
        "total_credit": fmt_num(credit_sum),
    }
    VOUCHERS.append(voucher)
    NEXT_VOUCHER_ID += 1
    return jsonify({"code": 0, "voucher": voucher}), 201


def find_voucher(vid):
    return next((v for v in VOUCHERS if v["id"] == vid), None)


@app.post("/api/vouchers/<int:vid>/audit")
def audit_voucher(vid):
    if not is_authorized():
        return jsonify({"code": 401, "msg": "未登录或 Token 无效"}), 401
    v = find_voucher(vid)
    if not v:
        return jsonify({"code": 404, "msg": "凭证不存在"}), 404
    if v["status"] != "草稿":
        return jsonify({"code": 400, "msg": f"当前状态为「{v['status']}」，仅草稿凭证允许审核"}), 400
    v["status"] = "已审核"
    v["auditor"] = "财务主管"
    return jsonify({"code": 0, "voucher": v})


@app.post("/api/vouchers/<int:vid>/unaudit")
def unaudit_voucher(vid):
    if not is_authorized():
        return jsonify({"code": 401, "msg": "未登录或 Token 无效"}), 401
    v = find_voucher(vid)
    if not v:
        return jsonify({"code": 404, "msg": "凭证不存在"}), 404
    if v["status"] != "已审核":
        return jsonify({"code": 400, "msg": "仅「已审核」凭证允许反审核"}), 400
    v["status"] = "草稿"
    v["auditor"] = ""
    return jsonify({"code": 0, "voucher": v})


@app.post("/api/vouchers/<int:vid>/post")
def post_voucher(vid):
    if not is_authorized():
        return jsonify({"code": 401, "msg": "未登录或 Token 无效"}), 401
    v = find_voucher(vid)
    if not v:
        return jsonify({"code": 404, "msg": "凭证不存在"}), 404
    if v["status"] != "已审核":
        return jsonify({"code": 400, "msg": "凭证须先审核通过后才可过账"}), 400
    v["status"] = "已过账"
    return jsonify({"code": 0, "voucher": v})


@app.post("/api/vouchers/<int:vid>/void")
def void_voucher(vid):
    if not is_authorized():
        return jsonify({"code": 401, "msg": "未登录或 Token 无效"}), 401
    v = find_voucher(vid)
    if not v:
        return jsonify({"code": 404, "msg": "凭证不存在"}), 404
    if v["status"] == "已过账":
        return jsonify({"code": 400, "msg": "已过账凭证不可直接作废，请采用红字冲销"}), 400
    v["status"] = "已作废"
    return jsonify({"code": 0, "voucher": v})


@app.get("/api/invoices")
def list_invoices():
    company_id = request.args.get("company", "c1")
    period = request.args.get("period", "2026-12")
    direction = (request.args.get("direction") or "").strip()
    status = (request.args.get("status") or "").strip()
    q = (request.args.get("q") or "").strip().lower()
    items = [i for i in INVOICES if i["company_id"] == company_id and i["period"] == period]
    if direction and direction != "all":
        items = [i for i in items if i["direction"] == direction]
    if status and status != "all":
        items = [i for i in items if i["status"] == status]
    if q:
        items = [i for i in items if q in i["invoice_no"].lower() or q in i["counterparty"].lower()]
    return jsonify({"code": 0, "items": list(reversed(items))})


@app.post("/api/invoices")
def create_invoice():
    global NEXT_INVOICE_ID
    if not is_authorized():
        return jsonify({"code": 401, "msg": "请先登录后再录入发票"}), 401
    body = request.get_json(silent=True) or {}
    company_id = body.get("company_id", "c1")
    period = body.get("period", "2026-12")
    direction = body.get("direction", "output")
    inv_type = body.get("invoice_type", "数电专票")
    counterparty = (body.get("counterparty") or "").strip()
    if direction not in ("output", "input"):
        return jsonify({"code": 400, "msg": "发票方向不合法"}), 400
    if not counterparty:
        return jsonify({"code": 400, "msg": "往来单位名称不能为空"}), 400
    try:
        amount = to_money(body.get("amount"))
        rate = Decimal(str(body.get("tax_rate", "0.13")))
    except (ValueError, InvalidOperation):
        return jsonify({"code": 400, "msg": "不含税金额或税率格式有误"}), 400
    if amount <= 0:
        return jsonify({"code": 400, "msg": "不含税金额必须大于 0"}), 400
    if rate < 0 or rate > Decimal("0.20"):
        return jsonify({"code": 400, "msg": "税率超出合理范围"}), 400

    tax = (amount * rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    total = amount + tax
    inv_no = (body.get("invoice_no") or f"2611{NEXT_INVOICE_ID:012d}").strip()
    inv = {
        "id": NEXT_INVOICE_ID,
        "company_id": company_id,
        "period": period,
        "invoice_no": inv_no,
        "direction": direction,
        "invoice_type": inv_type,
        "counterparty": counterparty,
        "date": body.get("date") or str(date.today()),
        "amount": fmt_num(amount),
        "tax_rate": float(rate),
        "tax": fmt_num(tax),
        "total": fmt_num(total),
        "status": "已开具" if direction == "output" else "待认证",
        "voucher_no": "",
    }
    INVOICES.append(inv)
    NEXT_INVOICE_ID += 1
    return jsonify({"code": 0, "invoice": inv}), 201


def find_invoice(iid):
    return next((i for i in INVOICES if i["id"] == iid), None)


@app.post("/api/invoices/<int:iid>/certify")
def certify_invoice(iid):
    if not is_authorized():
        return jsonify({"code": 401, "msg": "未登录或 Token 无效"}), 401
    inv = find_invoice(iid)
    if not inv:
        return jsonify({"code": 404, "msg": "发票不存在"}), 404
    if inv["direction"] != "input" or inv["status"] != "待认证":
        return jsonify({"code": 400, "msg": "仅「待认证」的进项发票支持勾选认证"}), 400
    inv["status"] = "已认证"
    return jsonify({"code": 0, "invoice": inv})


@app.post("/api/invoices/<int:iid>/red-flush")
def red_flush_invoice(iid):
    if not is_authorized():
        return jsonify({"code": 401, "msg": "未登录或 Token 无效"}), 401
    inv = find_invoice(iid)
    if not inv:
        return jsonify({"code": 404, "msg": "发票不存在"}), 404
    if inv["status"] == "已红冲":
        return jsonify({"code": 400, "msg": "该发票已红冲，请勿重复操作"}), 400
    inv["status"] = "已红冲"
    return jsonify({"code": 0, "invoice": inv})


@app.post("/api/invoices/<int:iid>/generate-voucher")
def generate_voucher_from_invoice(iid):
    global NEXT_VOUCHER_ID
    if not is_authorized():
        return jsonify({"code": 401, "msg": "未登录或 Token 无效"}), 401
    inv = find_invoice(iid)
    if not inv:
        return jsonify({"code": 404, "msg": "发票不存在"}), 404
    if inv["status"] == "已红冲":
        return jsonify({"code": 400, "msg": "已红冲发票不可生成正常凭证"}), 400
    if inv["voucher_no"]:
        return jsonify({"code": 400, "msg": f"该发票已生成凭证 {inv['voucher_no']}"}), 400

    amt = to_money(inv["amount"])
    tax = to_money(inv["tax"])
    total = amt + tax
    if inv["direction"] == "output":
        summary = f"销项开票-{inv['counterparty']}"
        entries = [
            {"summary": summary, "subject": "1122 应收账款", "debit": fmt_num(total), "credit": 0.00},
            {"summary": "确认主营业务收入", "subject": "6001 主营业务收入", "debit": 0.00, "credit": fmt_num(amt)},
        ]
        if tax > 0:
            entries.append({
                "summary": "销项税额",
                "subject": "222102 应交税费-应交增值税(销项税额)",
                "debit": 0.00,
                "credit": fmt_num(tax),
            })
    else:
        summary = f"进项采购-{inv['counterparty']}"
        entries = [
            {"summary": summary, "subject": "6602 管理费用", "debit": fmt_num(amt), "credit": 0.00},
        ]
        if tax > 0:
            entries.append({
                "summary": "进项税额",
                "subject": "222101 应交税费-应交增值税(进项税额)",
                "debit": fmt_num(tax),
                "credit": 0.00,
            })
        entries.append({"summary": "应付/银行结算", "subject": "1002 银行存款", "debit": 0.00, "credit": fmt_num(total)})

    vno = next_voucher_no(inv["company_id"], inv["period"], "记")
    voucher = {
        "id": NEXT_VOUCHER_ID,
        "company_id": inv["company_id"],
        "period": inv["period"],
        "voucher_no": vno,
        "voucher_type": "记",
        "date": inv["date"],
        "summary": summary,
        "status": "草稿",
        "creator": "智能生凭证",
        "auditor": "",
        "entries": entries,
        "total_debit": fmt_num(total),
        "total_credit": fmt_num(total),
    }
    VOUCHERS.append(voucher)
    NEXT_VOUCHER_ID += 1
    inv["voucher_no"] = vno
    return jsonify({"code": 0, "voucher": voucher, "invoice": inv}), 201


@app.get("/api/tax/summary")
def tax_summary():
    company_id = request.args.get("company", "c1")
    period = request.args.get("period", "2026-12")
    return jsonify({"code": 0, "summary": build_tax_summary(company_id, period)})


@app.post("/api/tax/declare")
def declare_tax():
    if not is_authorized():
        return jsonify({"code": 401, "msg": "请先登录后再提交税务申报"}), 401
    body = request.get_json(silent=True) or {}
    company_id = body.get("company_id", "c1")
    period = body.get("period", "2026-12")
    key = f"{company_id}:{period}"
    if key in TAX_DECLARATIONS:
        return jsonify({"code": 400, "msg": "本期已完成申报，请勿重复提交"}), 400
    receipt = f"VAT-{period.replace('-', '')}-{company_id.upper()}-001"
    TAX_DECLARATIONS[key] = {"receipt_no": receipt, "declared_at": str(date.today())}
    return jsonify({"code": 0, "summary": build_tax_summary(company_id, period)})


@app.get("/api/products")
def legacy_products():
    return jsonify({"code": 0, "items": LEGACY_PRODUCTS})


@app.post("/api/orders")
def legacy_create_order():
    global NEXT_LEGACY_ORDER_ID
    if not is_authorized():
        return jsonify({"code": 401, "msg": "未登录或 Token 无效"}), 401
    body = request.get_json(silent=True) or {}
    product = next((p for p in LEGACY_PRODUCTS if p["id"] == body.get("product_id")), None)
    qty = body.get("quantity")
    if not product:
        return jsonify({"code": 404, "msg": "商品不存在"}), 404
    if not isinstance(qty, int) or isinstance(qty, bool) or qty <= 0:
        return jsonify({"code": 400, "msg": "购买数量必须为正整数"}), 400
    order = {
        "order_id": NEXT_LEGACY_ORDER_ID,
        "product_id": product["id"],
        "product_name": product["name"],
        "unit_price": product["price"],
        "quantity": qty,
        "total_amount": product["price"] * qty,
    }
    LEGACY_ORDERS[NEXT_LEGACY_ORDER_ID] = order
    NEXT_LEGACY_ORDER_ID += 1
    return jsonify({"code": 0, "order": order}), 201


@app.get("/api/orders/<int:order_id>")
def legacy_get_order(order_id):
    if not is_authorized():
        return jsonify({"code": 401, "msg": "未登录或 Token 无效"}), 401
    order = LEGACY_ORDERS.get(order_id)
    if not order:
        return jsonify({"code": 404, "msg": "订单不存在"}), 404
    return jsonify({"code": 0, "order": order})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
