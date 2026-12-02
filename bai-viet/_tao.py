# Tạo trang Blog ĐẠI LÊ AI: python3 bai-viet/_tao.py  (chạy ở thư mục gốc repo)
import json, os, html
D = os.path.dirname(os.path.abspath(__file__))
FONT = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700&family=Source+Serif+4:opsz,wght@8..60,400;8..60,500;8..60,600&display=swap" rel="stylesheet"><link rel="stylesheet" href="/css/moi.css?v=11">'
ZALO = 'https://zalo.me/g/a9my3sx1ov0fsihenx6e'
HOC_THU = 'https://hoc.lequydai.com/ba-ngay/dang-ky/'  # mọi bài blog đều dẫn về khoá học thử miễn phí (27-11-2026)

DAU = '''<header class="dau"><div class="khung">
<a href="/"><img src="/img/logo-duong.png" alt="ĐẠI LÊ AI"></a>
<button class="mo-menu" aria-label="Mở menu" onclick="document.querySelector('.menu').classList.toggle('mo')">☰</button>
<nav class="menu"><a href="/#khoa-hoc">Khoá học</a><a href="/#combo">Combo</a><a href="/#cong-cu">Dùng thử miễn phí</a><a href="/bai-viet/">Blog</a><a href="https://hoc.lequydai.com">Đăng nhập</a><a class="nut nut-nho" href="%s">Học miễn phí</a></nav>
</div></header>''' % HOC_THU
CHAN = '''<footer class="chan"><div class="khung"><img src="/img/logo-duong.png" alt="ĐẠI LÊ AI">
<a href="/#san-pham">Sản phẩm</a><a href="/#khoa-hoc">Khoá học</a><a href="https://lequydai.com/congcu/">Công cụ</a><a href="/bai-viet/">Blog</a><a href="https://hoc.lequydai.com">Học viên</a><a href="https://zalo.me/0972782782">Zalo 0972 782 782</a><a href="/dieu-khoan/">Điều khoản</a><a href="/chinh-sach-bao-mat/">Chính sách bảo mật</a>
<span style="width:100%%">© 2026 lequydai.com</span></div></footer>
<div class="thanh"><span>Học thử 3 ngày, mỗi ngày một sản phẩm thật</span><a class="nut nut-nho" href="%s">Học miễn phí</a></div>''' % HOC_THU

CHU_DE = ['Công cụ AI miễn phí', 'Chatbot Zalo chăm khách', 'Làm video bằng AI', 'Vận hành bằng Agent', 'Vibe Coding']

O = {
 'hocthu': ('', 'Học thử miễn phí 3 ngày, mỗi ngày làm ra một sản phẩm thật', 'Ngày 1 có trợ lý AI của riêng bạn, Ngày 2 có trang web giới thiệu, Ngày 3 có quà tặng hút khách. Không cần biết code, dùng ChatGPT hoặc Claude bản miễn phí là đủ.', 'Nhận khoá miễn phí →', HOC_THU),
 'donmay': ('sang', 'Nhận DỌN MÁY miễn phí', 'File nằm trong tin nhắn đã ghim của nhóm Zalo. Vào nhóm, tải về, 2 nút bấm là xong.', 'Vào nhóm Zalo nhận file →', ZALO),
 'congcu': ('sang', 'Dùng thử 4 công cụ AI miễn phí của ĐẠI LÊ AI', 'Nói ra chữ, Tóm ảnh, Dọn máy, Cắt nhanh: bấm là có kết quả, không cần mua.', 'Xem 4 công cụ miễn phí →', 'https://lequydai.com/congcu/#mien-phi'),
 'chu': ('sang', 'Dùng thử NÓI RA CHỮ ngay', 'Chạy trên trình duyệt, miễn phí, chỉ cần khoá Gemini của bạn.', 'Mở chu.lequydai.com →', 'https://chu.lequydai.com'),
 'zaloai': ('', 'Zalo AI: bot soạn tin trả lời khách cho bạn', 'Bắt đầu bằng chế độ Nháp, bạn duyệt rồi bot mới gửi. Gói 1 năm 368.000đ, gói trọn đời 868.000đ cho 1 máy.', 'Xem Zalo AI →', 'https://lequydai.com/zalo-ai/'),
 'vanhanh': ('', 'Muốn việc lặp lại tự chạy mỗi ngày?', 'Khoá VẬN HÀNH AGENT chỉ bạn dựng đội nhân viên AI: giao việc, hẹn giờ cho AI tự làm, chatbot trả lời khách. Cầm tay chỉ việc, 16 bài.', 'Xem khoá VẬN HÀNH AGENT →', '/van-hanh/'),
 'video': ('', 'Có chữ rồi, làm luôn thành video', 'Khoá tặng miễn phí: làm video AI đầu tiên trong 30 phút, có giọng nói, không cần lên hình.', 'Nhận khoá tặng →', 'https://hoc.lequydai.com/tang/dang-ky/'),
 'vibe': ('', 'Muốn tự làm chatbot của riêng bạn?', 'Khoá 28 NGÀY VIBE CODING: tự làm bot chăm khách trên Zalo và Facebook bằng AI, mỗi ngày một bước nhỏ.', 'Xem khoá 28 NGÀY VIBE CODING →', '/vibe-coding/'),
}

_D = json.load(open(os.path.join(D, 'bai.json'), encoding='utf-8'))
BAI = _D['bai']
KH = _D['khoa_hoc']
BAI.sort(key=lambda b: b['iso'], reverse=True)  # bài mới nhất lên đầu

def o_html(k):
    kieu, h, p, nut, url = O[k]
    return f'<aside class="o-qua {kieu}"><h2>{h}</h2><p>{p}</p><a class="nut" href="{url}">{nut}</a></aside>'

def trang(b):
    lien = [x for x in BAI if x['slug'] != b['slug']][:2]
    ld = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": b['tieu_de'], "description": b['mo_ta'], "datePublished": b['iso'], "author": {"@type": "Person", "@id": "https://lequydai.com/gioi-thieu/#dai", "name": "Lê Quý Đại", "alternateName": "Đại Lê", "url": "https://lequydai.com/gioi-thieu/"}, "image": f"https://lequydai.com/bai-viet/anh/{b['slug']}.jpg", "publisher": {"@type": "Organization", "name": "ĐẠI LÊ AI", "logo": {"@type": "ImageObject", "url": "https://lequydai.com/img/logo-duong.png"}}, "mainEntityOfPage": f"https://lequydai.com/bai-viet/{b['slug']}/", "dateModified": b['iso']}
    the = ''.join(f'<a class="the-bai" href="/bai-viet/{x["slug"]}/"><img src="/bai-viet/anh/{x["slug"]}.jpg" alt="" loading="lazy"><div class="nd"><span class="nhan">{x["cd"]}</span><h3>{x["tieu_de"]}</h3></div></a>' for x in lien)
    return f'''<!DOCTYPE html>
<html lang="vi"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(b['tieu_de'])} – ĐẠI LÊ AI</title>
<meta name="description" content="{html.escape(b['mo_ta'])}">
<meta property="og:title" content="{html.escape(b['tieu_de'])}"><meta property="og:description" content="{html.escape(b['mo_ta'])}">
<meta property="og:image" content="https://lequydai.com/bai-viet/anh/{b['slug']}.jpg"><meta property="og:type" content="article">
<link rel="canonical" href="https://lequydai.com/bai-viet/{b['slug']}/"><meta property="og:url" content="https://lequydai.com/bai-viet/{b['slug']}/"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:site_name" content="ĐẠI LÊ AI"><meta property="og:locale" content="vi_VN"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/img/cover-square.jpg?v=20261105">{FONT}
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script></head>
<body>{DAU}
<main><article class="bai">
<a class="nho" href="/bai-viet/" style="text-decoration:none">← Blog</a>
<div class="meta"><span class="cd">{b['cd']}</span><span>{b['phut']} phút đọc</span><span>Ngày {b['ngay']}</span><span>Viết bởi <a href="/gioi-thieu/" rel="author">Đại Lê</a></span></div>
<h1>{b['tieu_de']}</h1>
<p class="phu">{b['mo_ta']}</p>
<div class="bia"><img src="/bai-viet/anh/{b['slug']}.jpg" alt="{html.escape(b['tieu_de'])}"></div>
<div class="tra-loi"><b>Trả lời nhanh</b><p>{b['tra_loi']}</p></div>
{b['than']}
{o_html('hocthu')}
{''.join(o_html(k) for k in b['o'])}
</article>
<section class="lien-quan"><h2>Bài liên quan</h2><div class="luoi luoi-2">{the}</div></section>
</main>{CHAN}</body></html>'''

for b in BAI:
    os.makedirs(f'{D}/{b["slug"]}', exist_ok=True)
    open(f'{D}/{b["slug"]}/index.html', 'w').write(trang(b))

ds = [{k: b[k] for k in ('slug', 'cd', 'tieu_de', 'mo_ta', 'ngay')} for b in BAI] + [{'slug': k['slug'], 'cd': k['cd'], 'tieu_de': k['tieu_de'], 'mo_ta': k['mo_ta'], 'url': k['url'], 'loai': 'Khoá học'} for k in KH]
open(f'{D}/ds.js', 'w').write('window.BAI_VIET=' + json.dumps(ds, ensure_ascii=False) + ';')
json.dump([{k: b[k] for k in ('slug', 'bia', 'anh', 'cd')} for b in BAI + KH], open('/tmp/bia.json', 'w'), ensure_ascii=False)

loc = ''.join(f'<button data-cd="{c}">{c}</button>' for c in CHU_DE)
open(f'{D}/index.html', 'w').write(f'''<!DOCTYPE html>
<html lang="vi"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Blog AI cho người bán hàng online: dễ làm, làm được ngay – ĐẠI LÊ AI</title>
<meta name="description" content="Bài hướng dẫn dùng ChatGPT hoặc Claude cho người kinh doanh một mình: trả lời khách, viết bài, làm video, làm trang web, chatbot Zalo. Đọc 5 phút, làm được ngay.">
<link rel="canonical" href="https://lequydai.com/bai-viet/"><meta property="og:title" content="Blog AI cho người bán hàng online – ĐẠI LÊ AI"><meta property="og:description" content="Đọc 5 phút, làm được ngay."><meta property="og:image" content="https://lequydai.com/img/chia-se/trang-chu.jpg?v=20261129"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:url" content="https://lequydai.com/bai-viet/"><meta property="og:type" content="website"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/img/cover-square.jpg?v=20261105">{FONT}</head>
<body>{DAU}
<main class="khoi"><div class="khung">
<div class="dau-khoi"><span class="nhan">Blog</span><h1>AI cho người kinh doanh, <span class="vet">nói bằng lời thường</span>.</h1>
<p class="phu">Mỗi bài giải quyết một việc cụ thể: dễ làm, làm được ngay, tiết kiệm thời gian.</p></div>
<div class="loc"><button class="on" data-cd="">Tất cả</button>{loc}</div>
<div class="luoi luoi-3" id="ds"></div>
</div></main>{CHAN}
<script src="/bai-viet/ds.js?v=2"></script>
<script>
function ve(cd){{document.getElementById('ds').innerHTML=BAI_VIET.filter(function(b){{return !cd||b.cd===cd}}).map(function(b){{return '<a class="the-bai" href="'+(b.url||'/bai-viet/'+b.slug+'/')+'"><img src="/bai-viet/anh/'+b.slug+'.jpg" alt="" loading="lazy"><div class="nd"><span class="nhan">'+(b.loai?'Khoá học · ':'')+b.cd+'</span><h3>'+b.tieu_de+'</h3><p>'+b.mo_ta+'</p></div></a>'}}).join('')||'<p class="phu">Chủ đề này sắp có bài, bạn quay lại sau nhé.</p>'}}
document.querySelectorAll('.loc button').forEach(function(x){{x.onclick=function(){{document.querySelectorAll('.loc button').forEach(function(y){{y.classList.remove('on')}});x.classList.add('on');ve(x.dataset.cd)}}}});ve('');
</script></body></html>''')

# Sơ đồ trang cho công cụ tìm kiếm: tự cập nhật mỗi lần dựng blog (26-11-2026)
import datetime as _dt
def _ngay(b):
    try:
        d, m, y = b['ngay'].split('/'); return f'{y}-{int(m):02d}-{int(d):02d}'
    except Exception:
        return _dt.date.today().isoformat()
_goc = ['', 'gioi-thieu/', 'bai-viet/', 'chuyen-giao/', 'zalo-ai/', 'zalo-ai/mua/', 'naoso/', 'congcu/', 'congcu/giong/', 'congcu/go-bang-giong/', 'congcu/don-may/', 'congcu/cat-nhanh/']
_u = [f'<url><loc>https://lequydai.com/{p}</loc><lastmod>{_dt.date.today().isoformat()}</lastmod></url>' for p in _goc]
_u += [f'<url><loc>https://lequydai.com/bai-viet/{b["slug"]}/</loc><lastmod>{_ngay(b)}</lastmod></url>' for b in BAI]
open(f'{D}/../sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(_u) + '\n</urlset>\n')
print('ok', len(BAI))
