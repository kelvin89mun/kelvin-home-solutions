#!/usr/bin/env python3
"""Build the three aircond landing pages from the product data in index.html.

    python3 _tools/build_aircond_pages.py

Writes:
    aircond-ipoh/index.html      (English)
    zh/aircond-ipoh/index.html   (Chinese)
    ms/aircond-ipoh/index.html   (Malay)

Prices, images and model names come from `productData` in index.html, so run
this again after changing any aircond price there. Folders starting with "_"
are not published by GitHub Pages, so this script stays private to the repo.
"""
import html
import json
import re
import subprocess
import urllib.parse
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SITE = "https://subscribe-smarthome.com"
WA_PHONE = "601176060833"
WA_DISPLAY = "011-7606 0833"
ADS_ID = "AW-11021213892"
ADS_CONVERSION = "AW-11021213892/6MwxCNmlrqgcEMTBqYcp"
SLUG = "aircond-ipoh"

# ---------------------------------------------------------------- product data
NODE_EXTRACT = r"""
const fs=require('fs');const text=fs.readFileSync(process.argv[1],'utf8');
const start=text.indexOf('const productData = [');if(start<0)throw new Error('productData not found');
let i=start+'const productData = '.length;let d=0,s=false,q='';const o=i;
for(;i<text.length;i++){const c=text[i];
 if(s){if(c==='\\'){i++;continue}if(c===q)s=false}
 else{if(c==="'"||c==='"'){s=true;q=c}else if(c==='['||c==='{')d++;else if(c===']'||c==='}'){d--;if(d===0)break}}}
const productData=eval(text.slice(o,i+1));
process.stdout.write(JSON.stringify(productData.map((p,idx)=>Object.assign({idx},p))));
"""


def load_aircond():
    out = subprocess.run(["node", "-e", NODE_EXTRACT, str(REPO / "index.html")],
                         check=True, capture_output=True, text=True).stdout
    items = []
    for p in json.loads(out):
        if p.get("category") != "ac" or not p.get("price"):
            continue
        m = re.search(r"(\d(?:\.\d)?)\s*HP", p["title"], re.I)
        hp = float(m.group(1)) if m else None
        price = int(re.sub(r"\D", "", p["price"]) or 0)
        old = p.get("oldPrice") if p.get("oldPrice") and p.get("oldPrice") != p["price"] else None
        if not p.get("contractOff"):
            raise SystemExit(f"{p['title']}: the page text is written for an 'RM off every month' promo "
                             "(contractOff). Update the texts in T for the new promo before rebuilding.")
        p6 = next((pl[2] for pl in p.get("plans", []) if "every 6 months" in pl[0]), None)
        img = p["img"]
        local = REPO / urllib.parse.unquote(img.split(SITE + "/", 1)[-1])
        size = None
        try:
            from PIL import Image
            with Image.open(local) as im:
                size = im.size
        except Exception:
            pass
        name = re.sub(r"^LG\s+(Aircond\s+)?", "", p["title"])          # "1.5 HP S3-Q12JAYPP", "AI Air 1.5 HP ..."
        heading = re.sub(r"\s*\d(?:\.\d)?\s*HP\s*", " ", name).strip()   # HP is shown on its own line
        items.append(dict(idx=p["idx"], title=p["title"], name=name, heading=heading,
                          hp=hp, price=p["price"], price_num=price, old=old, off=p["contractOff"], p6=p6,
                          img=img, img_size=size))
    items.sort(key=lambda x: (x["hp"] if x["hp"] is not None else 99, x["price_num"]))
    if not items:
        raise SystemExit("no aircond products found in index.html")
    return items


# ---------------------------------------------------------------- page text
T = {
    "en": dict(
        path=f"/{SLUG}/", html_lang="en-MY", hreflang="en-MY", og_locale="en_MY", label="EN",
        title="LG Aircond Ipoh – Monthly Subscription & Rental Plans | Kelvin Chan",
        desc="LG aircond monthly plans in Ipoh, Perak: from {min}/month, {off} off every month for the whole "
             "contract. No deposit, installation included. Independent LG Subscribe consultant Kelvin Chan.",
        eyebrow="Authorized LG Subscribe consultant · Ipoh, Perak",
        h1="LG Aircond in Ipoh — Monthly Subscription Plans",
        lead="Get a new LG aircond on a monthly plan instead of paying in full. I'm Kelvin Chan, an "
             "independent LG Subscribe consultant based in Ipoh (consultant ID M260389). I help you pick "
             "the right HP, apply, and arrange the installation.",
        badges=["No deposit", "Installation included", "From {min}/month"],
        cta="💬 WhatsApp: help me pick",
        pick_msg="Hi Kelvin, I want an aircond. My room is about ___ sq ft, in ___ area. Which one do you recommend?",
        prices_h="LG aircond monthly prices", per="/month",
        prices_note="Early Wave promo (17 Dec 2026 – 31 Mar 2027): {off} off every month for the whole contract. "
                    "Prices are 5-year plans with LG servicing every 12 months; servicing every 6 months costs "
                    "{diff} more a month. T&C apply.",
        hp_label="{hp} HP", promo_line="normal {old}/month · {off} off until contract end",
        p6_line="With servicing every 6 months: {p6}/month",
        ask="💬 Ask", details="Details",
        ask_msg="Hi Kelvin, I'm interested in the {model} aircond (from your Ipoh aircond page). "
                "Can you share the price and installation details?",
        img_alt="LG {model} air conditioner",
        inst_h="What the installation covers",
        inst=["Installed by an LG-appointed installer",
              "Includes up to 10 ft of copper piping",
              "Extra piping and trunking are charged by the installer directly; the amount is confirmed "
              "with you before work starts"],
        size_h="Which HP for my room?",
        size=["Up to about 120 sq ft: 1.0 HP", "About 120–200 sq ft: 1.5 HP",
              "About 200–300 sq ft: 2.0 HP", "About 300 sq ft and above, or a living room: 2.5 HP"],
        size_note="A rough guide. Sun-facing rooms and top floors may need a bigger unit — ask me.",
        steps_h="How to apply",
        steps=["WhatsApp me your room size and area",
               "I recommend a model and plan, then send you LG's application link",
               "Fill in your details, verify your credit card and sign the contract online",
               "LG confirms the order and arranges delivery and installation"],
        faq_h="Frequently asked questions",
        faq=[("Who can apply? Is there a deposit?",
              "Malaysian legal residents aged 18 and above can apply, subject to LG's review. There's no "
              "deposit; the monthly fee is auto-debited from your card."),
             ("What does the promo price mean?",
              "This round's Early Wave promo (17 Dec 2026 – 31 Mar 2027) takes {off} off the monthly fee for "
              "the whole contract. The prices on this page already include it. T&C apply."),
             ("Do I pay extra for installation?",
              "Installation is included, with up to 10 ft of copper piping. If your unit needs more piping "
              "or trunking, the installer charges you directly and confirms the amount with you before "
              "starting work."),
             ("How long is the contract? Is servicing included?",
              "This promo's aircond plans are 5 years. An LG technician services your unit every 12 months, "
              "or every 6 months for {diff} more a month. WhatsApp me and I'll help you choose."),
             ("Do you only serve Ipoh?",
              "I'm based in Ipoh and serve Ipoh and the rest of Perak. Customers elsewhere in Malaysia can "
              "also apply through me.")],
        final_h="Not sure which one to pick?",
        final_p="Send me your room size and area on WhatsApp. I'll recommend the right model and work out "
                "what you'll pay each month.",
        float_cta="💬 WhatsApp Kelvin",
        home="All LG products",
        footer_who="Kelvin Chan (Chan Kar Mun) · Independent LG Subscribe consultant, ID M260389 · Ipoh, Perak",
        footer_note="This is an independent consultant website, not the official LG website. Prices are LG "
                    "promotional prices and may change. T&C apply.",
        crumb_home="Home",
    ),
    "zh": dict(
        path=f"/zh/{SLUG}/", html_lang="zh-Hans-MY", hreflang="zh-MY", og_locale="zh_MY", label="中文",
        title="怡保 LG 冷气月付配套（订阅／租用）｜Kelvin Chan",
        desc="怡保 LG 冷气每月付款订阅：{min}/月起，整个合约每月减 {off}。不用订金，包安装。"
             "驻怡保的独立 LG Subscribe 订阅顾问 Kelvin Chan（编号 M260389）。",
        eyebrow="LG Subscribe 授权订阅顾问 · 霹雳怡保",
        h1="怡保 LG 冷气月付配套",
        lead="不用一次付清，每月付款就能装新的 LG 冷气。我是 Kelvin Chan，驻怡保的独立 LG Subscribe "
             "订阅顾问（顾问编号 M260389），帮你挑对匹数、办申请、安排安装。",
        badges=["不用订金", "包安装", "{min}/月起"],
        cta="💬 WhatsApp：帮我挑冷气",
        pick_msg="Kelvin 你好，我想装冷气，房间大约___平方尺，住在___区，你推荐哪一台？",
        prices_h="LG 冷气每月价钱", per="/月",
        prices_note="早鸟优惠（2026年12月17日至2027年3月31日）：整个合约每月减 {off}。价钱为 5 年配套、"
                    "LG 每 12 个月上门保养一次；每 6 个月保养一次的配套，每月多 {diff}。条规与条件适用。",
        hp_label="{hp} 匹", promo_line="原价 {old}/月 · 每月减 {off} 到合约结束",
        p6_line="每 6 个月保养一次：{p6}/月",
        ask="💬 咨询", details="详情",
        ask_msg="Kelvin 你好，我对 {model} 冷气有兴趣（从怡保冷气页面看到的），可以给我价钱和安装详情吗？",
        img_alt="LG {model} 冷气",
        inst_h="安装包含什么",
        inst=["由 LG 指定的安装师傅安装",
              "包含最多 10 尺铜管",
              "超出的铜管和线槽（trunking）由安装师傅直接向你收费，开工前会先跟你确认金额"],
        size_h="我的房间该选几匹？",
        size=["约 120 平方尺以内：1.0 匹", "约 120–200 平方尺：1.5 匹",
              "约 200–300 平方尺：2.0 匹", "约 300 平方尺以上或客厅：2.5 匹"],
        size_note="大概参考。西晒的房间或顶楼可能需要大一级，欢迎问我。",
        steps_h="申请步骤",
        steps=["WhatsApp 告诉我房间大小和住哪一区",
               "我推荐合适的型号和配套，再发 LG 的申请链接给你",
               "填资料、验证信用卡，在线签合约",
               "LG 确认订单，安排送货和安装"],
        faq_h="常见问题",
        faq=[("谁可以申请？要订金吗？",
              "18 岁以上的马来西亚合法居民都可以申请，需通过 LG 审核。不用订金，月费每月从你的卡自动扣款。"),
             ("优惠价是什么意思？",
              "这期早鸟优惠（2026年12月17日至2027年3月31日）整个合约每月减 {off}，页面上的价钱已经减好了。条规与条件适用。"),
             ("安装要另外付钱吗？",
              "安装已包含，最多 10 尺铜管。如果需要更长的铜管或线槽，由安装师傅直接收费，开工前会先跟你确认金额。"),
             ("合约多长？包不包保养？",
              "这期优惠的冷气配套是 5 年。LG 师傅每 12 个月上门保养一次；想每 6 个月保养一次，每月多 {diff}。"
              "WhatsApp 我，我帮你选。"),
             ("只服务怡保吗？",
              "我在怡保，服务怡保和霹雳各地；马来西亚其他地方的客户也可以通过我申请。")],
        final_h="不知道选哪一台？",
        final_p="WhatsApp 发给我房间大小和地区，我帮你挑合适的型号，算好每月要付多少。",
        float_cta="💬 WhatsApp Kelvin",
        home="全部 LG 产品",
        footer_who="Kelvin Chan（Chan Kar Mun）· 独立 LG Subscribe 订阅顾问，编号 M260389 · 霹雳怡保",
        footer_note="本网站为独立顾问网站，不是 LG 官方网站。价钱为 LG 促销价，可能会变动。条规与条件适用。",
        crumb_home="首页",
    ),
    "ms": dict(
        path=f"/ms/{SLUG}/", html_lang="ms-MY", hreflang="ms-MY", og_locale="ms_MY", label="BM",
        title="Aircond LG Ipoh – Pelan Langganan & Sewa Bulanan | Kelvin Chan",
        desc="Aircond LG dengan bayaran bulanan di Ipoh, Perak: dari {min}/bulan, {off} off setiap bulan "
             "sepanjang kontrak. Tiada deposit, termasuk pemasangan. Perunding LG Subscribe bebas, Kelvin Chan.",
        eyebrow="Perunding LG Subscribe bertauliah · Ipoh, Perak",
        h1="Aircond LG di Ipoh — Pelan Bayaran Bulanan",
        lead="Dapatkan aircond LG baharu dengan bayaran bulanan, tanpa perlu bayar penuh sekali gus. Saya "
             "Kelvin Chan, perunding LG Subscribe bebas di Ipoh (ID perunding M260389). Saya bantu anda pilih "
             "HP yang sesuai, memohon dan atur pemasangan.",
        badges=["Tiada deposit", "Termasuk pemasangan", "Dari {min}/bulan"],
        cta="💬 WhatsApp: tolong pilihkan",
        pick_msg="Hi Kelvin, saya nak pasang aircond. Saiz bilik lebih kurang ___ kps, kawasan ___. "
                 "Yang mana anda cadangkan?",
        prices_h="Harga bulanan aircond LG", per="/bulan",
        prices_note="Promosi Early Wave (17 Dis 2026 – 31 Mac 2027): {off} off setiap bulan sepanjang kontrak. "
                    "Harga ialah pelan 5 tahun dengan servis LG setiap 12 bulan; servis setiap 6 bulan {diff} "
                    "lebih sebulan. Tertakluk pada T&S.",
        hp_label="{hp} HP", promo_line="harga biasa {old}/bulan · {off} off hingga tamat kontrak",
        p6_line="Servis setiap 6 bulan: {p6}/bulan",
        ask="💬 Tanya", details="Butiran",
        ask_msg="Hi Kelvin, saya berminat dengan aircond {model} (dari halaman aircond Ipoh). "
                "Boleh kongsi harga dan butiran pemasangan?",
        img_alt="Aircond LG {model}",
        inst_h="Apa yang termasuk dalam pemasangan",
        inst=["Dipasang oleh pemasang yang dilantik LG",
              "Termasuk paip kuprum sehingga 10 kaki",
              "Paip tambahan dan trunking dicaj terus oleh pemasang; jumlahnya disahkan dengan anda "
              "sebelum kerja bermula"],
        size_h="Berapa HP untuk bilik saya?",
        size=["Sehingga kira-kira 120 kps: 1.0 HP", "Kira-kira 120–200 kps: 1.5 HP",
              "Kira-kira 200–300 kps: 2.0 HP", "300 kps ke atas atau ruang tamu: 2.5 HP"],
        size_note="Panduan kasar sahaja. Bilik yang terkena matahari atau tingkat atas mungkin perlukan "
                  "unit lebih besar — tanya saya.",
        steps_h="Cara memohon",
        steps=["WhatsApp saiz bilik dan kawasan anda",
               "Saya cadangkan model dan pelan, kemudian hantar pautan permohonan LG",
               "Isi maklumat, sahkan kad kredit dan tandatangan kontrak dalam talian",
               "LG sahkan pesanan dan atur penghantaran serta pemasangan"],
        faq_h="Soalan lazim",
        faq=[("Siapa boleh memohon? Perlu deposit?",
              "Pemastautin sah Malaysia berumur 18 tahun ke atas boleh memohon, tertakluk pada semakan LG. "
              "Tiada deposit; yuran bulanan didebit secara automatik daripada kad anda."),
             ("Apa maksud harga promosi?",
              "Promosi Early Wave (17 Dis 2026 – 31 Mac 2027) memberi {off} off yuran bulanan sepanjang kontrak. "
              "Harga di halaman ini sudah ditolak. Tertakluk pada T&S."),
             ("Perlu bayar lebih untuk pemasangan?",
              "Pemasangan termasuk, dengan paip kuprum sehingga 10 kaki. Jika perlu paip lebih panjang atau "
              "trunking, pemasang akan caj terus dan sahkan jumlahnya dengan anda sebelum kerja bermula."),
             ("Berapa lama kontrak? Termasuk servis?",
              "Pelan aircond dalam promosi ini ialah 5 tahun. Juruteknik LG servis unit anda setiap 12 bulan, "
              "atau setiap 6 bulan dengan tambahan {diff} sebulan. WhatsApp saya untuk bantu pilih."),
             ("Hanya untuk Ipoh?",
              "Saya berpangkalan di Ipoh dan melayan pelanggan di Ipoh serta seluruh Perak. Pelanggan di "
              "negeri lain di Malaysia juga boleh memohon melalui saya.")],
        final_h="Tak pasti nak pilih yang mana?",
        final_p="Hantar saiz bilik dan kawasan anda di WhatsApp. Saya akan cadangkan model yang sesuai dan "
                "kira bayaran bulanan anda.",
        float_cta="💬 WhatsApp Kelvin",
        home="Semua produk LG",
        footer_who="Kelvin Chan (Chan Kar Mun) · Perunding LG Subscribe bebas, ID M260389 · Ipoh, Perak",
        footer_note="Ini laman web perunding bebas, bukan laman web rasmi LG. Harga ialah harga promosi LG "
                    "dan boleh berubah. Tertakluk pada T&S.",
        crumb_home="Laman utama",
    ),
}
ORDER = ["en", "zh", "ms"]

CSS = """
:root{--red:#c41e3a;--ink:#10131c;--muted:#4c5566;--line:rgba(16,19,28,.09);--bg:#f6f7fb;--wa:#1fae55}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 Manrope,Inter,"PingFang SC","Noto Sans SC","Microsoft YaHei",system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;padding-bottom:76px}
a{color:var(--red)}
img{max-width:100%;height:auto}
.wrap{max-width:1040px;margin:0 auto;padding:0 16px}
.top{background:#fff;border-bottom:1px solid var(--line);position:sticky;top:0;z-index:5}
.top .wrap{display:flex;align-items:center;justify-content:space-between;gap:12px;height:56px}
.brand img{height:26px;width:auto;display:block}
.langs{display:flex;gap:4px;background:#f1f2f6;border-radius:10px;padding:3px}
.langs a{font-size:.8rem;font-weight:700;color:var(--muted);text-decoration:none;padding:4px 10px;border-radius:8px}
.langs a[aria-current=page]{background:var(--red);color:#fff}
.hero{padding:28px 0 8px}
.eyebrow{display:inline-block;margin:0 0 10px;font-size:.74rem;font-weight:800;letter-spacing:.04em;text-transform:uppercase;color:var(--red);background:#fde8ec;border-radius:999px;padding:4px 12px}
h1{font-size:clamp(1.6rem,5.4vw,2.4rem);line-height:1.2;margin:0 0 12px;letter-spacing:-.01em}
.lead{color:var(--muted);margin:0 0 14px;max-width:46em}
.badges{list-style:none;padding:0;margin:0 0 18px;display:flex;flex-wrap:wrap;gap:8px}
.badges li{background:#fff;border:1px solid var(--line);border-radius:999px;padding:5px 12px;font-size:.84rem;font-weight:700}
.btn{display:inline-block;text-decoration:none;font-weight:800;border-radius:12px;padding:13px 20px;font-size:1rem}
.btn.wa{background:var(--wa);color:#fff}
section{margin:26px 0}
h2{font-size:1.3rem;line-height:1.3;margin:0 0 8px}
.note{color:var(--muted);font-size:.86rem;margin:0 0 14px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px}
.card{background:#fff;border:1px solid var(--line);border-radius:14px;overflow:hidden;display:flex;flex-direction:column}
.card-img{background:#fff;height:130px;display:flex;align-items:center;justify-content:center;padding:10px;border-bottom:1px solid var(--line)}
.card-img img{max-height:110px;width:auto;object-fit:contain}
.card-b{padding:12px 14px 14px;display:flex;flex-direction:column;gap:2px;flex:1}
.hp{margin:0;font-size:.76rem;font-weight:800;color:var(--red);letter-spacing:.03em}
.card h3{margin:0 0 6px;font-size:.98rem;line-height:1.35}
.price{margin:0;font-size:.9rem;color:var(--muted)}
.price b{font-size:1.45rem;color:var(--ink)}
.sub{margin:0 0 10px;font-size:.8rem;color:var(--muted)}
.actions{margin-top:auto;display:flex;gap:8px}
.btn-sm{flex:1;text-align:center;text-decoration:none;font-weight:800;font-size:.86rem;border-radius:10px;padding:9px 8px}
.btn-sm.wa{background:var(--wa);color:#fff}
.btn-sm.ghost{border:1px solid var(--line);color:var(--ink);background:#fff}
.two{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:12px}
.box{background:#fff;border:1px solid var(--line);border-radius:14px;padding:16px 18px}
.box h2{font-size:1.1rem}
.box ul,.box ol{margin:0;padding-left:20px}
.box li{margin:4px 0}
.box .note{margin:8px 0 0}
details{background:#fff;border:1px solid var(--line);border-radius:12px;margin:8px 0;padding:0 16px}
summary{cursor:pointer;font-weight:800;padding:13px 0;list-style:none}
summary::-webkit-details-marker{display:none}
summary::after{content:"+";float:right;color:var(--red);font-weight:800}
details[open] summary::after{content:"–"}
details p{margin:0 0 14px;color:var(--muted)}
.final{background:#fff;border:1px solid var(--line);border-radius:16px;padding:20px 18px;text-align:center}
.final p{color:var(--muted);margin:0 0 14px}
footer{border-top:1px solid var(--line);background:#fff;padding:18px 0 22px;font-size:.8rem;color:var(--muted)}
footer p{margin:4px 0}
footer nav{display:flex;flex-wrap:wrap;gap:12px;margin-top:8px}
footer nav a{font-weight:700;text-decoration:none}
.wa-float{position:fixed;left:12px;right:12px;bottom:12px;z-index:10;text-align:center;background:var(--wa);color:#fff;text-decoration:none;font-weight:800;border-radius:14px;padding:14px;box-shadow:0 8px 24px rgba(16,19,28,.22)}
@media(min-width:760px){.wa-float{left:auto;right:20px;bottom:20px;padding:13px 22px}body{padding-bottom:0}}
"""


def e(s):
    return html.escape(str(s), quote=True)


def wa(msg):
    return f"https://api.whatsapp.com/send?phone={WA_PHONE}&text={urllib.parse.quote(msg)}"


def build(lang, items):
    t = T[lang]
    home = "/" if lang == "en" else f"/?lang={lang}"   # home page opens in the same language
    min_price = min(items, key=lambda i: i["price_num"])["price"]
    offs = {i["off"] for i in items}
    diffs = {int(re.sub(r"\D", "", i["p6"])) - i["price_num"] for i in items if i["p6"]}
    if len(offs) != 1 or len(diffs) != 1:
        raise SystemExit("aircond models no longer share one discount / one servicing price gap: update the texts")
    fmt = dict(min=min_price, off=offs.pop(), diff=f"RM{diffs.pop()}")
    url = SITE + t["path"]

    alternates = "\n".join(
        f'<link rel="alternate" hreflang="{T[l]["hreflang"]}" href="{SITE}{T[l]["path"]}">' for l in ORDER
    ) + f'\n<link rel="alternate" hreflang="x-default" href="{SITE}{T["en"]["path"]}">'
    langs = "".join(
        f'<a href="{T[l]["path"]}" hreflang="{T[l]["hreflang"]}" lang="{T[l]["html_lang"]}"'
        + (' aria-current="page"' if l == lang else "") + f'>{T[l]["label"]}</a>' for l in ORDER
    )

    cards = []
    for it in items:
        hp = t["hp_label"].format(hp=f'{it["hp"]:.1f}') if it["hp"] is not None else ""
        size = f' width="{it["img_size"][0]}" height="{it["img_size"][1]}"' if it["img_size"] else ""
        promo = (f'<p class="sub">{e(t["promo_line"].format(old=it["old"], off=it["off"]))}'
                 + (f'<br>{e(t["p6_line"].format(p6=it["p6"]))}' if it["p6"] else "") + '</p>')
        cards.append(
            f'<article class="card">'
            f'<div class="card-img"><img src="{e(it["img"])}" alt="{e(t["img_alt"].format(model=it["name"]))}"'
            f'{size} loading="lazy" decoding="async"></div>'
            f'<div class="card-b"><p class="hp">{e(hp)}</p><h3>{e(it["heading"])}</h3>'
            f'<p class="price"><b>{e(it["price"])}</b>{e(t["per"])}</p>{promo}'
            f'<div class="actions"><a class="btn-sm wa" href="{e(wa(t["ask_msg"].format(model=it["name"])))}">{e(t["ask"])}</a>'
            f'<a class="btn-sm ghost" href="{home}#detail-{it["idx"]}">{e(t["details"])}</a></div>'
            f'</div></article>'
        )

    faq = "\n".join(
        f'<details><summary>{e(q.format(**fmt))}</summary><p>{e(a.format(**fmt))}</p></details>'
        for q, a in t["faq"]
    )
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": t["title"],
             "description": t["desc"].format(**fmt), "inLanguage": t["hreflang"],
             "isPartOf": {"@id": SITE + "/#website"}, "about": {"@id": SITE + "/#consultant"}},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": t["crumb_home"], "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": t["h1"], "item": url}]},
        ],
    }
    pick = wa(t["pick_msg"])
    badges = "".join(f"<li>✓ {e(b.format(**fmt))}</li>" for b in t["badges"])
    lis = lambda xs: "".join(f"<li>{e(x)}</li>" for x in xs)

    return f"""<!DOCTYPE html>
<html lang="{t['html_lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t['title'])}</title>
<meta name="description" content="{e(t['desc'].format(**fmt))}">
<meta name="robots" content="index, follow">
<meta name="theme-color" content="#c41e3a">
<link rel="canonical" href="{url}">
{alternates}
<link rel="icon" type="image/png" href="/images/favicon.png">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{e(t['title'])}">
<meta property="og:description" content="{e(t['desc'].format(**fmt))}">
<meta property="og:image" content="{SITE}/images/Hero516.jpg">
<meta property="og:locale" content="{t['og_locale']}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;600;700;800&amp;display=swap" rel="stylesheet">
<style>{CSS}</style>
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=1)}
</script>
<script async src="https://www.googletagmanager.com/gtag/js?id={ADS_ID}"></script>
<script>
window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}
gtag('js',new Date());gtag('config','{ADS_ID}');
document.addEventListener('click',function(ev){{var a=ev.target.closest&&ev.target.closest('a');
if(a&&a.href&&a.href.indexOf('api.whatsapp.com')!==-1){{gtag('event','conversion',{{'send_to':'{ADS_CONVERSION}','value':1.0,'currency':'MYR'}});}}}});
</script>
</head>
<body>
<header class="top"><div class="wrap">
<a class="brand" href="{home}"><img src="/images/logo1.png" alt="Kelvin Chan – LG Subscribe" width="156" height="26"></a>
<nav class="langs" aria-label="Language">{langs}</nav>
</div></header>
<main class="wrap">
<section class="hero">
<p class="eyebrow">{e(t['eyebrow'])}</p>
<h1>{e(t['h1'])}</h1>
<p class="lead">{e(t['lead'])}</p>
<ul class="badges">{badges}</ul>
<a class="btn wa" href="{e(pick)}">{e(t['cta'])}</a>
</section>
<section id="prices">
<h2>{e(t['prices_h'])}</h2>
<p class="note">{e(t['prices_note'].format(**fmt))}</p>
<div class="grid">
{chr(10).join(cards)}
</div>
</section>
<section class="two">
<div class="box"><h2>{e(t['inst_h'])}</h2><ul>{lis(t['inst'])}</ul></div>
<div class="box"><h2>{e(t['size_h'])}</h2><ul>{lis(t['size'])}</ul><p class="note">{e(t['size_note'])}</p></div>
</section>
<section class="box"><h2>{e(t['steps_h'])}</h2><ol>{lis(t['steps'])}</ol></section>
<section id="faq">
<h2>{e(t['faq_h'])}</h2>
{faq}
</section>
<section class="final">
<h2>{e(t['final_h'])}</h2>
<p>{e(t['final_p'])}</p>
<a class="btn wa" href="{e(pick)}">{e(t['cta'])}</a>
</section>
</main>
<footer><div class="wrap">
<p><strong>{e(t['footer_who'])}</strong></p>
<p>WhatsApp {WA_DISPLAY}</p>
<p>{e(t['footer_note'])}</p>
<nav><a href="{home}">{e(t['home'])}</a>{langs}</nav>
</div></footer>
<a class="wa-float" href="{e(pick)}">{e(t['float_cta'])}</a>
</body>
</html>
"""


def main():
    items = load_aircond()
    for lang in ORDER:
        out = REPO / T[lang]["path"].strip("/") / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(build(lang, items), encoding="utf-8")
        print(f"wrote {out.relative_to(REPO)}  ({len(items)} aircond models)")


if __name__ == "__main__":
    main()
