# Đăng một bài Blog mỗi ngày, KHÔNG cần Claude:  python3 bai-viet/_dang.py
# Thứ tự lấy bài:
#   1) Bài viết sẵn trong bai-viet/kho/*.json (lấy tệp đứng đầu theo tên)
#   2) Hết kho và có khoá GEMINI_API_KEY: Gemini viết theo dòng đầu của bai-viet/tieu-de.txt,
#      hết tiêu đề thì Gemini tự đề xuất chủ đề theo 5 chuyên mục
#   3) Không có gì: dừng, không đăng
# Mỗi bài đều qua bộ kiểm tra (kiem) trước khi đăng. Bài hỏng bị đổi đuôi thành .loi kèm lý do.
import json, os, re, sys, glob, html, subprocess, datetime, urllib.request, urllib.error

D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D)
BAI_JSON = f'{D}/bai.json'; KHO = f'{D}/kho'; TIEU_DE = f'{D}/tieu-de.txt'
CHU_DE = ['Công cụ AI miễn phí', 'Chatbot Zalo chăm khách', 'Làm video bằng AI', 'Vận hành bằng Agent', 'Vibe Coding']
O_HOP = {'Công cụ AI miễn phí': ['congcu', 'chu'], 'Chatbot Zalo chăm khách': ['zaloai', 'vanhanh'],
         'Làm video bằng AI': ['video', 'congcu'], 'Vận hành bằng Agent': ['vanhanh', 'congcu'], 'Vibe Coding': ['vibe', 'vanhanh']}
O_DUOC = ['congcu', 'donmay', 'chu', 'zaloai', 'vanhanh', 'video', 'vibe']
THE_DUOC = {'p', 'h2', 'h3', 'ul', 'ol', 'li', 'b', 'strong', 'em', 'a', 'br'}
CAM = ['thầy đại', 'thu nhập thụ động', 'làm giàu', 'bảo hiểm', 'naoso', 'bình luận bên dưới', 'bình luận phía dưới',
       'ôm kho', 'cam kết doanh thu', 'đại lê - đại lê', 'daile.ai', 'là một ai', 'mô hình ngôn ngữ',
       'tôi từng hướng dẫn', 'học viên của tôi', 'khách của tôi', 'một chị chủ shop', 'một anh chủ shop', 'mình từng hướng dẫn']


def hom_nay():
    if os.environ.get('NGAY'): return datetime.date.fromisoformat(os.environ['NGAY'])
    return (datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None) + datetime.timedelta(hours=7)).date()


def chu_tran(s):
    return html.unescape(re.sub(r'<[^>]+>', ' ', s))


def kiem(b, ds, may_viet=False):
    """Trả về danh sách lỗi. Rỗng là bài đạt."""
    loi = []
    for k in ['slug', 'cd', 'tieu_de', 'bia', 'mo_ta', 'tra_loi', 'than', 'o']:
        if not b.get(k): loi.append(f'thiếu trường {k}')
    if loi: return loi
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+){2,11}', b['slug']) or len(b['slug']) > 70: loi.append('slug phải không dấu, nối gạch, 3 đến 12 từ')
    if b['slug'] in [x['slug'] for x in ds] or os.path.isdir(f"{D}/{b['slug']}"): loi.append('slug đã có bài')
    if b['cd'] not in CHU_DE: loi.append('chuyên mục không thuộc 5 chuyên mục')
    t = b['tieu_de'].strip()
    if not 20 <= len(t) <= 110: loi.append('tiêu đề phải 20 đến 110 ký tự')
    if t.upper() == t: loi.append('tiêu đề viết hoa cả câu')
    if t.lower() in [x['tieu_de'].strip().lower() for x in ds]: loi.append('trùng tiêu đề bài cũ')
    bia = b['bia'].split('|')
    if len(bia) != 3 or any(not 1 <= len(x.strip()) <= 22 for x in bia): loi.append('bìa phải đúng 3 dòng, mỗi dòng tối đa 22 ký tự')
    if len(b['mo_ta']) > 170: loi.append('mô tả dài quá 170 ký tự')
    if not 60 <= len(b['tra_loi']) <= 480: loi.append('ô trả lời nhanh phải 60 đến 480 ký tự')
    if not isinstance(b['o'], list) or len(b['o']) != 2 or any(x not in O_DUOC for x in b['o']): loi.append('trường o phải là 2 ô trong: ' + ', '.join(O_DUOC))
    than = b['than']
    for the in set(re.findall(r'</?\s*([a-zA-Z0-9]+)', than)):
        if the.lower() not in THE_DUOC: loi.append(f'thẻ <{the}> không được dùng')
    if re.search(r'\son\w+\s*=|javascript:|style\s*=', than, re.I): loi.append('thân bài có mã lạ')
    for u in re.findall(r'href\s*=\s*["\']([^"\']+)', than):
        if not re.match(r'https://([a-z0-9-]+\.)?lequydai\.com(/|$)|https://zalo\.me/|/', u): loi.append(f'đường dẫn ngoài không được phép: {u[:60]}')
    if '<h2' not in than: loi.append('thân bài chưa có mục <h2>')
    chu = chu_tran(than); so_chu = len(chu.split())
    if not 250 <= so_chu <= 750: loi.append(f'thân bài {so_chu} chữ, cần 250 đến 750')
    for p in re.findall(r'<p[^>]*>(.*?)</p>', than, re.S):
        if len(chu_tran(p).split()) > 150: loi.append('có đoạn dài quá 150 chữ'); break
    hd = b.get('hoi_dap') or []
    if hd and (not isinstance(hd, list) or any(not isinstance(x, dict) or not x.get('hoi') or not x.get('dap') for x in hd)): loi.append('hoi_dap phải là danh sách các mục có hoi và dap'); hd = []
    ca = (t + ' ' + b['mo_ta'] + ' ' + b['tra_loi'] + ' ' + chu + ' ' + ' '.join(x['hoi'] + ' ' + x['dap'] for x in hd)).lower()
    for c in CAM:
        if c in ca: loi.append(f'có cụm bị cấm: "{c}"')
    if 'chatgpt' in ca and 'claude' not in ca: loi.append('nhắc ChatGPT thì phải ghi "ChatGPT hoặc Claude"')
    if may_viet:
        # Chuẩn tìm kiếm: bài máy viết phải có từ khoá chính đặt đúng chỗ và có mục hỏi đáp
        tk = [w for w in re.split(r'\s+', str(b.get('tu_khoa', '')).lower().strip()) if w]
        if not 2 <= len(tk) <= 7: loi.append('thiếu tu_khoa (từ khoá chính, 2 đến 7 chữ)')
        else:
            co = lambda van: all(w in van.lower() for w in tk)
            if not co(t): loi.append('tiêu đề chưa chứa đủ các chữ của từ khoá chính')
            if not co(b['mo_ta']): loi.append('mô tả chưa chứa đủ các chữ của từ khoá chính')
            if not co(b['tra_loi'] + ' ' + ' '.join(chu.split()[:150])): loi.append('150 chữ đầu bài chưa chứa đủ các chữ của từ khoá chính')
        if not 3 <= len(hd) <= 5: loi.append('cần 3 đến 5 câu hỏi đáp trong hoi_dap')
        elif any(not x['hoi'].strip().endswith('?') or not 12 <= len(x['dap'].split()) <= 80 for x in hd): loi.append('mỗi câu hỏi phải kết thúc bằng dấu hỏi, mỗi câu trả lời 12 đến 80 chữ')
        if len(re.findall(r'href\s*=', than)) > 3: loi.append('thân bài có quá 3 đường dẫn')
        if re.search(r'\d+\s*%', ca): loi.append('có số phần trăm (dễ là số bịa)')
        if re.search(r'\d{1,3}([.,]\d{3})+\s*(đ|đồng|vnd)|\d+\s*(triệu|tỷ|nghìn đồng)', ca): loi.append('có số tiền (giá thay đổi, không ghi trong bài)')
        if re.search(r'theo (một )?(nghiên cứu|khảo sát|thống kê)', ca): loi.append('dẫn nghiên cứu/khảo sát không có nguồn')
    return loi


def hoan_thien(b, ngay):
    b = {k: b[k] for k in ['slug', 'cd', 'tieu_de', 'bia', 'mo_ta', 'tra_loi', 'than', 'o', 'tu_khoa', 'hoi_dap'] if k in b}
    b['phut'] = max(2, round(len(chu_tran(b.get('than', '')).split()) / 220))
    b['ngay'] = ngay.strftime('%d/%m/%Y'); b['iso'] = ngay.isoformat()
    return b


# ---------------- Gemini ----------------
def goi(url, khoa, body=None):
    rq = urllib.request.Request(url, data=json.dumps(body).encode() if body else None,
                                headers={'x-goog-api-key': khoa, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(rq, timeout=150) as r: return json.loads(r.read().decode())


def ds_mo_hinh(khoa):
    """Danh sách mô hình để thử lần lượt: bản flash mới nhất trước, rồi các bản cũ hơn, cuối cùng là tên chung."""
    if os.environ.get('GEMINI_MODEL'): return [os.environ['GEMINI_MODEL'], 'gemini-flash-latest']
    ung = []
    try:
        ds = goi('https://generativelanguage.googleapis.com/v1beta/models?pageSize=200', khoa).get('models', [])
        for m in ds:
            ten = m.get('name', '').replace('models/', '')
            g = re.fullmatch(r'gemini-(\d+(?:\.\d+)?)-flash', ten)
            if g and 'generateContent' in m.get('supportedGenerationMethods', []): ung.append((float(g.group(1)), ten))
    except Exception as e:
        print('Không liệt kê được mô hình:', e)
    return [t for _, t in sorted(ung, reverse=True)][:3] + ['gemini-flash-latest']


HAN_GEMINI = [0]   # mốc giờ phải dừng chờ Gemini để còn kịp lấy bài dự phòng


def goi_gemini(khoa, body):
    """Gọi Gemini; máy chủ bận (429, 500, 503) thì chờ rồi thử lại, vẫn bận thì đổi sang mô hình kế tiếp."""
    import time
    loi_cuoi = None
    ds = ds_mo_hinh(khoa); print('Thử lần lượt:', ', '.join(ds))
    for mh in ds:
        for lan in range(2):
            if HAN_GEMINI[0] and time.time() > HAN_GEMINI[0]: raise TimeoutError('quá thời gian dành cho Gemini')
            try:
                kq = goi(f'https://generativelanguage.googleapis.com/v1beta/models/{mh}:generateContent', khoa, body)
                print('Mô hình Gemini:', mh); return kq
            except urllib.error.HTTPError as e:
                loi_cuoi = e
                if e.code in (429, 500, 503): print(f'{mh} đang bận (mã {e.code}): ' + e.read().decode()[:160].replace(chr(10), ' ')); time.sleep(15); continue
                if e.code in (400, 404): print(f'{mh} không dùng được (mã {e.code}): ' + e.read().decode()[:200]); break
                raise
            except Exception as e:   # quá giờ chờ hoặc đứt mạng: đổi sang mô hình kế tiếp
                loi_cuoi = e; print(f'{mh} không trả lời ({type(e).__name__}), đổi mô hình'); break
    raise loi_cuoi


LUAT = open(f'{D}/CAU-LENH-GEMINI.md', encoding='utf-8').read() if os.path.exists(f'{D}/CAU-LENH-GEMINI.md') else ''


def gemini_viet(khoa, ds, de_bai, loi_truoc=''):
    cu = '\n'.join('- ' + x['tieu_de'] for x in ds[-60:])
    if de_bai:
        viec = f'Viết bài cho đề sau.\nChuyên mục: {de_bai["cd"]}\nTiêu đề gợi ý: {de_bai["tieu_de"]}\nTừ khoá SEO: {de_bai.get("tu_khoa", "")}'
    else:
        dem = {c: sum(1 for x in ds[-15:] if x['cd'] == c) for c in CHU_DE}
        cd = min(CHU_DE, key=lambda c: dem[c])
        viec = f'Tự chọn một chủ đề MỚI, cụ thể, hữu ích cho người bán hàng nhỏ, thuộc chuyên mục: {cd}. Không trùng ý với các bài đã đăng.'
    prompt = (LUAT + '\n\n=== VIỆC HÔM NAY ===\n' + viec + '\n\n=== CÁC BÀI ĐÃ ĐĂNG (không viết trùng) ===\n' + cu +
              (('\n\n=== LẦN TRƯỚC BÀI BỊ TỪ CHỐI VÌ ===\n' + loi_truoc + '\nSửa đúng các lỗi này.') if loi_truoc else '') +
              '\n\nChỉ trả về MỘT đối tượng JSON đúng các trường đã nêu, không thêm chữ nào khác.')
    kq = goi_gemini(khoa, {'contents': [{'parts': [{'text': prompt}]}], 'generationConfig': {'responseMimeType': 'application/json', 'temperature': 0.8}})
    chu = ''.join(p.get('text', '') for p in kq['candidates'][0]['content']['parts'])
    chu = re.sub(r'^```(?:json)?|```$', '', chu.strip(), flags=re.M).strip()
    b = json.loads(chu)
    if isinstance(b, list): b = b[0]
    if b.get('cd') in O_HOP and (not isinstance(b.get('o'), list) or len(b['o']) != 2 or any(x not in O_DUOC for x in b['o'])): b['o'] = O_HOP[b['cd']]
    return b


def de_bai_ke():
    if not os.path.exists(TIEU_DE): return None, None
    dong = open(TIEU_DE, encoding='utf-8').read().split('\n')
    for i, d in enumerate(dong):
        d2 = d.strip()
        if not d2 or d2.startswith('#'): continue
        p = [x.strip() for x in d2.split('|')]
        if len(p) >= 2 and p[0] in CHU_DE: return {'cd': p[0], 'tieu_de': p[1], 'tu_khoa': p[2] if len(p) > 2 else ''}, i
        return {'cd': CHU_DE[0] if len(p) < 2 else p[0], 'tieu_de': p[-1] if len(p) < 2 else p[1], 'tu_khoa': ''}, i
    return None, None


def xoa_dong(i):
    dong = open(TIEU_DE, encoding='utf-8').read().split('\n'); del dong[i]
    open(TIEU_DE, 'w', encoding='utf-8').write('\n'.join(dong))


def viet_lai(ngay, data):
    """Gemini viết lại đầy đủ bài của một ngày đã đăng, giữ nguyên đường dẫn (04-12-2026)."""
    import time
    ds = data['bai']; cu = next((x for x in ds if x['iso'] == ngay.isoformat()), None)
    if not cu: print(f'Ngày {ngay} chưa có bài để viết lại.'); return 1
    khoa = os.environ.get('GEMINI_API_KEY', '').strip()
    if not khoa: print('CHƯA CÓ KHOÁ GEMINI_API_KEY trong Secrets.'); return 1
    khac = [x for x in ds if x is not cu]
    de = {'cd': cu['cd'], 'tieu_de': cu['tieu_de'], 'tu_khoa': cu.get('tu_khoa', '')}
    loi_truoc = ''; HAN_GEMINI[0] = time.time() + 600
    for lan in range(5):
        if time.time() > HAN_GEMINI[0]: print('Hết thời gian chờ Gemini.'); break
        try:
            b = hoan_thien(gemini_viet(khoa, khac, de, loi_truoc), ngay)
            b['slug'] = cu['slug']
            if cu.get('anh'): b['anh'] = cu['anh']
            loi = [l for l in kiem(b, khac, may_viet=True) if l != 'slug đã có bài']
        except urllib.error.HTTPError as e:
            print('Gemini báo lỗi', e.code, e.read().decode()[:300]); loi = ['Gemini lỗi ' + str(e.code)]; b = None
        except Exception as e:
            loi = ['Gemini trả về không đúng dạng: ' + str(e)[:200]]; b = None
        if not loi:
            data['bai'][ds.index(cu)] = b
            json.dump(data, open(BAI_JSON, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            bia = f"{D}/anh/{b['slug']}.jpg"
            if os.path.exists(bia): os.remove(bia)
            subprocess.check_call([sys.executable, f'{D}/_bia.py'], cwd=R)
            subprocess.check_call([sys.executable, f'{D}/_tao.py'], cwd=R)
            print(f"ĐÃ VIẾT LẠI: {b['tieu_de']} · {len(chu_tran(b['than']).split())} chữ · https://lequydai.com/bai-viet/{b['slug']}/")
            out = os.environ.get('GITHUB_OUTPUT')
            if out: open(out, 'a').write(f"slug={b['slug']}\nngay={b['ngay']}\n")
            return 0
        print(f'Lần {lan + 1} chưa đạt:', '; '.join(loi)); loi_truoc = '\n'.join(loi)
    print('Gemini chưa viết lại được, bài cũ giữ nguyên.'); return 1


# ---------------- Chạy ----------------
def main():
    ngay = hom_nay(); data = json.load(open(BAI_JSON, encoding='utf-8')); ds = data['bai']
    if os.environ.get('THU_GEMINI'):   # chạy thử: Gemini viết một bài, máy kiểm tra, KHÔNG đăng
        khoa = os.environ.get('GEMINI_API_KEY', '').strip()
        if not khoa: print('CHƯA CÓ KHOÁ GEMINI_API_KEY trong Secrets.'); return 1
        de, _ = de_bai_ke(); b = hoan_thien(gemini_viet(khoa, ds, de), ngay); loi = kiem(b, ds, may_viet=True)
        print('THỬ GEMINI · tiêu đề:', b.get('tieu_de'), '· số chữ:', len(chu_tran(b.get('than', '')).split()))
        print('KẾT QUẢ KIỂM TRA:', 'ĐẠT' if not loi else 'CHƯA ĐẠT · ' + '; '.join(loi)); return 0
    if os.environ.get('VIET_LAI'): return viet_lai(ngay, data)
    if any(x['iso'] == ngay.isoformat() for x in ds) and not os.environ.get('EP'):
        print(f'Hôm nay {ngay} đã có bài, không đăng thêm.'); return 0
    bai = None; nguon = ''
    khoa = os.environ.get('GEMINI_API_KEY', '').strip()

    def tu_gemini():
        import time
        de, vi_tri = de_bai_ke(); loi_truoc = ''; HAN_GEMINI[0] = time.time() + 420   # tối đa 7 phút cho Gemini
        for lan in range(4):
            if time.time() > HAN_GEMINI[0]: print('Hết 7 phút dành cho Gemini.'); break
            try:
                b = hoan_thien(gemini_viet(khoa, ds, de, loi_truoc), ngay); loi = kiem(b, ds, may_viet=True)
            except urllib.error.HTTPError as e:
                print('Gemini báo lỗi', e.code, e.read().decode()[:300]); loi = ['Gemini lỗi ' + str(e.code)]; b = None
            except Exception as e:
                loi = ['Gemini trả về không đúng dạng: ' + str(e)[:200]]; b = None
            if not loi:
                if de is not None: xoa_dong(vi_tri)
                return b, 'Gemini' + (' · theo tiêu đề có sẵn' if de else ' · tự chọn chủ đề')
            print(f'Lần {lan + 1} chưa đạt:', '; '.join(loi)); loi_truoc = '\n'.join(loi)
        return None, ''

    def tu_kho():
        for f in sorted(glob.glob(f'{KHO}/*.json')):
            try: b = hoan_thien(json.load(open(f, encoding='utf-8')), ngay); loi = kiem(b, ds)
            except Exception as e: b = None; loi = ['tệp không đọc được: ' + str(e)]
            if loi:
                open(f + '.loi.txt', 'w', encoding='utf-8').write('\n'.join(loi)); os.rename(f, f + '.loi')
                print('Bỏ qua', os.path.basename(f), '·', '; '.join(loi)); continue
            os.remove(f); return b, 'kho dự phòng: ' + os.path.basename(f)
        return None, ''

    # Từ 04-12-2026: có khoá Gemini thì Gemini viết trước; Gemini hỏng thì lấy bài dự phòng trong kho để blog không đứt ngày
    if khoa:
        bai, nguon = tu_gemini()
        if not bai:
            gio = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).hour
            if gio < 13 and not os.environ.get('NGAY'):
                # Buổi sáng Gemini bận thì chưa dùng bài dự phòng vội: các lần chạy 09:20 và 13:20 sẽ thử Gemini lại
                print('Gemini chưa viết được. Chưa dùng bài dự phòng, lần chạy sau trong ngày sẽ thử lại.'); return 0
            print('Gemini chưa viết được bài đạt, chuyển sang bài dự phòng trong kho.')
    if not bai: bai, nguon = tu_kho()
    if not bai:
        print('Không có bài để đăng: ' + ('Gemini hỏng và kho dự phòng đã hết.' if khoa else 'chưa có khoá GEMINI_API_KEY và kho dự phòng đã hết.')); return 1 if khoa else 0
    data['bai'].append(bai)
    json.dump(data, open(BAI_JSON, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    subprocess.check_call([sys.executable, f'{D}/_bia.py'], cwd=R)
    subprocess.check_call([sys.executable, f'{D}/_tao.py'], cwd=R)
    print(f'ĐÃ DỰNG BÀI: {bai["tieu_de"]} · https://lequydai.com/bai-viet/{bai["slug"]}/ · nguồn {nguon}')
    con = len(glob.glob(f'{KHO}/*.json'))
    print(f'Kho dự phòng còn {con} bài.' + ('' if con > 3 or khoa else ' SẮP HẾT: thêm bài vào kho hoặc thêm khoá Gemini.'))
    out = os.environ.get('GITHUB_OUTPUT')
    if out: open(out, 'a').write(f'slug={bai["slug"]}\nngay={bai["ngay"]}\n')
    return 0


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'kiem':   # python3 bai-viet/_dang.py kiem <tệp.json>: chỉ kiểm tra, không đăng
        ds = json.load(open(BAI_JSON, encoding='utf-8'))['bai']; hong = 0
        for f in sys.argv[2:]:
            loi = kiem(hoan_thien(json.load(open(f, encoding='utf-8')), hom_nay()), ds)
            print(('ĐẠT  ' if not loi else 'HỎNG ') + os.path.basename(f) + ('' if not loi else ' · ' + '; '.join(loi))); hong += bool(loi)
        sys.exit(1 if hong else 0)
    sys.exit(main())
