# -*- coding: utf-8 -*-
"""Tin tuyển dụng (mục /tuyen-dung).

Nguồn dữ liệu chính: tab TinTuyenDung trong Google Sheets, sửa tại /quan-tri → mục "Tin tuyển dụng" (Apps Script bản 18).
Website đọc tin qua Apps Script (action=jobs) mỗi lần mở trang. Danh sách SEED dưới đây chỉ là bản dự phòng in sẵn
trong HTML (hiển thị khi chưa kết nối được Apps Script hoặc tab TinTuyenDung còn trống) và là dữ liệu mẫu để
"Đưa tin mẫu lên hệ thống" trên trang quản trị.

- /tuyen-dung: thẻ tin gọn (bấm mở tab mới trang chi tiết), nút Ứng tuyển trên từng thẻ.
- /viec-lam/?ma=<Mã tin>: trang chi tiết (JavaScript dựng từ dữ liệu, có JobPosting cho Google Việc làm).
- Nút "Ứng tuyển" mở form ứng viên chọn sẵn vị trí, hình thức; mã tin ghi vào đầu ô Ghi chú của hồ sơ.

Trường dữ liệu (trùng tên cột Apps Script):
ma, trangThai (Đang tuyển | Tạm ẩn | Đã tuyển), nhan (Tuyển gấp | Hot | Mới | trống), thuTu, tenViTri,
viTri (Giúp việc gia đình | Bảo mẫu, chăm bé | Chăm sóc người già | Quản gia | Đầu bếp gia đình | Hỗ trợ ngắn hạn),
hinhThuc (Ở lại cùng gia đình | Theo giờ / theo ca | Cả hai), luongTu, luongDen (triệu/tháng), luongGhiChu,
ngayNghi, thang13, diaDiem, tinh, thoiGianCan, thoiGianLam, moTa, yeuCau, quyenLoi (mỗi dòng 1 ý, "- " thành gạch đầu dòng),
ngayDang, hanTin (yyyy-mm-dd).
"""
import html, json
from datetime import date
E = html.escape

SEED = [
dict(**{"ma": "EH-BM-2812", "trangThai": "Đang tuyển", "nhan": "Tuyển gấp", "thuTu": "1", "tenViTri": "Bảo mẫu chăm bé sơ sinh 2 tuần tuổi, ở lại tại Minh Khai, Hai Bà Trưng", "viTri": "Bảo mẫu, chăm bé", "hinhThuc": "Ở lại cùng gia đình", "luongTu": "", "luongDen": "", "luongGhiChu": "75.000–90.000đ/giờ · ca 12 giờ/ngày, tùy kinh nghiệm", "ngayNghi": "", "thang13": "", "diaDiem": "Minh Khai, Hai Bà Trưng, Hà Nội", "tinh": "Hà Nội", "thoiGianCan": "Đi làm ngay", "thoiGianLam": "Ở lại cùng gia đình", "moTa": "Gia đình 3 người và bé 2 tuần tuổi.\n- Chăm bé sơ sinh: ăn, ngủ, tắm, vệ sinh\n- Theo dõi sức khỏe, giấc ngủ của bé và trao đổi với bố mẹ mỗi ngày", "yeuCau": "- Có kinh nghiệm chăm trẻ sơ sinh\n- Sức khỏe tốt, sạch sẽ, kiên nhẫn, yêu trẻ\n- Trung thực", "quyenLoi": "", "ngayDang": "2026-12-28", "hanTin": "2027-01-31"}),
dict(**{"ma": "EH-CNG-2812", "trangThai": "Đang tuyển", "nhan": "Mới", "thuTu": "2", "tenViTri": "Chăm sóc người cao tuổi, ở lại, trông đêm tại Đống Đa", "viTri": "Chăm sóc người già", "hinhThuc": "Ở lại cùng gia đình", "luongTu": "10", "luongDen": "25", "luongGhiChu": "Tùy kinh nghiệm", "ngayNghi": "", "thang13": "", "diaDiem": "Đống Đa, Hà Nội", "tinh": "Hà Nội", "thoiGianCan": "Đầu tháng 1/2027", "thoiGianLam": "Ở lại cùng gia đình, có trông đêm", "moTa": "Nhà phố tại Đống Đa.\n- Nhắc uống thuốc đúng giờ\n- Đi dạo nhẹ, trò chuyện cùng ông/bà\n- Trông đêm", "yeuCau": "- Có kinh nghiệm chăm sóc người cao tuổi\n- Kiên nhẫn, chu đáo, sức khỏe tốt\n- Trung thực", "quyenLoi": "", "ngayDang": "2026-12-28", "hanTin": "2027-01-31"}),
dict(**{"ma": "EH-GV-2812", "trangThai": "Đang tuyển", "nhan": "Mới", "thuTu": "3", "tenViTri": "Giúp việc kiêm chăm bé 11 tháng, ở lại tại biệt thự Hà Đông", "viTri": "Giúp việc gia đình", "hinhThuc": "Ở lại cùng gia đình", "luongTu": "10", "luongDen": "25", "luongGhiChu": "Tùy kinh nghiệm", "ngayNghi": "", "thang13": "", "diaDiem": "Hà Đông, Hà Nội", "tinh": "Hà Nội", "thoiGianCan": "Đầu tháng 1/2027", "thoiGianLam": "Ở lại cùng gia đình", "moTa": "Biệt thự tại Hà Đông, gia đình có bé 11 tháng.\n- Dọn dẹp nhà cửa, giặt giũ\n- Phụ chăm bé 11 tháng", "yeuCau": "- Có kinh nghiệm giúp việc và chăm trẻ nhỏ\n- Sạch sẽ, gọn gàng, yêu trẻ\n- Trung thực", "quyenLoi": "", "ngayDang": "2026-12-28", "hanTin": "2027-01-31"}),
dict(**{"ma": "EH-CNG-2812T", "trangThai": "Đang tuyển", "nhan": "Tuyển gấp", "thuTu": "4", "tenViTri": "Chăm cụ ông đi lại khó, ở lại ngắn hạn Tết tại Times City", "viTri": "Chăm sóc người già", "hinhThuc": "Ở lại cùng gia đình", "luongTu": "", "luongDen": "", "luongGhiChu": "Ca Tết báo lương riêng", "ngayNghi": "", "thang13": "", "diaDiem": "Times City, Hai Bà Trưng, Hà Nội", "tinh": "Hà Nội", "thoiGianCan": "27 Tết đến mùng 5 Tết", "thoiGianLam": "Ở lại cùng gia đình trong dịp Tết", "moTa": "Chăm cụ ông 83 tuổi đi lại khó, cụ bà khỏe ở cùng.\n- Dìu đi lại, hỗ trợ tắm rửa, thay bỉm\n- Theo dõi sức khỏe, ăn uống của cụ", "yeuCau": "- Có kinh nghiệm chăm người già đi lại khó\n- Sức khỏe tốt, kiên nhẫn, chu đáo\n- Làm được trọn dịp Tết", "quyenLoi": "", "ngayDang": "2026-12-28", "hanTin": "2027-01-31"}),
dict(**{"ma": "EH-GV-3012", "trangThai": "Đang tuyển", "nhan": "Mới", "thuTu": "5", "tenViTri": "Giúp việc kiêm chăm bé, ở lại tại Ba Đình", "viTri": "Giúp việc gia đình", "hinhThuc": "Ở lại cùng gia đình", "luongTu": "12", "luongDen": "15", "luongGhiChu": "", "ngayNghi": "", "thang13": "", "diaDiem": "Ba Đình, Hà Nội", "tinh": "Hà Nội", "thoiGianCan": "Từ 1/1/2027", "thoiGianLam": "Ở lại cùng gia đình", "moTa": "Gia đình có ông bà, bố mẹ và em bé.\n- Giúp việc nhà\n- Chăm bé", "yeuCau": "- Có kinh nghiệm chăm trẻ\n- Sạch sẽ\n- Trung thực", "quyenLoi": "", "ngayDang": "2026-12-30", "hanTin": "2027-01-31"}),
dict(**{"ma": "EH-BM-3012", "trangThai": "Đang tuyển", "nhan": "Mới", "thuTu": "6", "tenViTri": "Bảo mẫu nói được tiếng Anh, chăm bé 2,5 tháng cho gia đình nước ngoài", "viTri": "Bảo mẫu, chăm bé", "hinhThuc": "Theo giờ / theo ca", "luongTu": "", "luongDen": "", "luongGhiChu": "75.000–90.000đ/giờ, tùy kinh nghiệm", "ngayNghi": "", "thang13": "", "diaDiem": "Hà Nội", "tinh": "Hà Nội", "thoiGianCan": "Từ 13/1/2027", "thoiGianLam": "Từ 13/1/2027 đến cuối năm 2027", "moTa": "Gia đình nước ngoài có bé 2,5 tháng.\n- Chăm bé sơ sinh", "yeuCau": "- Giao tiếp được tiếng Anh\n- Có kinh nghiệm chăm trẻ sơ sinh", "quyenLoi": "", "ngayDang": "2026-12-30", "hanTin": "2027-01-31"}),
dict(**{"ma": "EH-DB-3012", "trangThai": "Đang tuyển", "nhan": "Mới", "thuTu": "7", "tenViTri": "Đầu bếp gia đình bán thời gian, nói được tiếng Anh, tại Tây Hồ", "viTri": "Đầu bếp gia đình", "hinhThuc": "Theo giờ / theo ca", "luongTu": "", "luongDen": "", "luongGhiChu": "Lương tính theo buổi, trao đổi khi phỏng vấn", "ngayNghi": "", "thang13": "", "diaDiem": "Tây Hồ, Hà Nội", "tinh": "Hà Nội", "thoiGianCan": "Đến khoảng 20/1/2027", "thoiGianLam": "2 buổi sáng/tuần, 4 giờ/buổi", "moTa": "- Nấu món Âu và món Việt healthy\n- Chia hộp\n- Dọn bếp", "yeuCau": "- Nói được tiếng Anh", "quyenLoi": "", "ngayDang": "2026-12-30", "hanTin": "2027-01-20"}),
]
FORM_POS = ['Giúp việc gia đình', 'Bảo mẫu, chăm bé', 'Chăm sóc người già', 'Quản gia', 'Đầu bếp gia đình']


# ---------- định dạng (giữ khớp với hàm cùng tên trong app.js) ----------
def num(v):
    try:
        f = float(str(v).replace(',', '.'))
        return ('%g' % f).replace('.', ',')
    except Exception:
        return ''

def salary(j):
    a, b = num(j.get('luongTu')), num(j.get('luongDen'))
    if a and b: return f'{a}–{b} triệu/tháng'
    if a: return f'Từ {a} triệu/tháng'
    if b: return f'Đến {b} triệu/tháng'
    # Lương theo giờ (bảo mẫu): để trống Lương từ/đến, ghi mức lương vào "Ghi chú lương"
    return (j.get('luongGhiChu') or '').strip() or 'Thỏa thuận'

def salary_note(j):
    """Ghi chú hiển thị dưới mức lương (bỏ trống khi ghi chú đã là mức lương)."""
    return '' if salary(j) == (j.get('luongGhiChu') or '').strip() else (j.get('luongGhiChu') or '')

def is_open(j, today=None):
    today = today or date.today().isoformat()
    return j['trangThai'] == 'Đang tuyển' and (not j.get('hanTin') or j['hanTin'] >= today)

def date_vi(iso):
    return f'{iso[8:10]}/{iso[5:7]}/{iso[:4]}' if iso and len(iso) >= 10 else ''

def ordered(jobs):
    vis = [j for j in jobs if j['trangThai'] != 'Tạm ẩn']
    op = sorted([j for j in vis if is_open(j)], key=lambda j: (float(j['thuTu']) if num(j.get('thuTu')) else 9e9, ''.join(chr(0x10FFFF - ord(c)) for c in j.get('ngayDang', ''))))
    done = sorted([j for j in vis if not is_open(j)], key=lambda j: j.get('ngayDang', ''), reverse=True)[:4]
    return op, done


def apply_attrs(code='', title='', pos='', mode=''):
    """Thuộc tính cho nút mở form ứng viên với tin được chọn sẵn (app.js đọc data-job-*)."""
    a = ' data-open="ungvien"'
    if code: a += f' data-job-code="{E(code)}"'
    if title: a += f' data-job-title="{E(title)}"'
    if pos: a += f' data-job-pos="{E(pos)}"'
    if mode: a += f' data-job-mode="{E(mode)}"'
    return a


def badge(j, op):
    if not op: return '<b class="jl-b jl-done">Đã tuyển</b>'
    n = j.get('nhan') or ''
    cls = {'Tuyển gấp': 'jl-hot', 'Hot': 'jl-hot', 'Mới': 'jl-new'}.get(n, 'jl-new')
    return f'<b class="jl-b {cls}">{E(n)}</b>' if n else ''


def card(j):
    """Thẻ tin gọn. Cả thẻ là liên kết mở tab mới; nút Ứng tuyển nằm trên lớp liên kết."""
    op = is_open(j)
    pos = j['viTri'] if j.get('viTri') in FORM_POS else ''
    apply = (f'<a class="jl-apply" href="#ung-tuyen"{apply_attrs(j["ma"], j["tenViTri"], pos, j.get("hinhThuc", ""))} data-track="job_apply">Ứng tuyển</a>' if op else '')
    meta = ' · '.join(x for x in [j.get('hinhThuc', ''), 'Có tháng lương 13' if (j.get('thang13') or '').lower().startswith('có') else ''] if x)
    return f'''<article class="jl-card{'' if op else ' is-done'}" id="{E(j['ma'])}">
  <span class="jl-logo" aria-hidden="true"><img src="/arch-mark.svg" alt="" width="34" height="40" loading="lazy"></span>
  <div class="jl-body">
    <h3><a class="jl-link" href="/viec-lam/?ma={E(j['ma'])}" target="_blank" rel="noopener" data-track="job_open">{E(j['tenViTri'])}</a></h3>
    <p class="jl-sal">{E(salary(j))}</p>
    <p class="jl-loc">{E(j.get('diaDiem', ''))}</p>
    {f'<p class="jl-meta">{E(meta)}</p>' if meta else ''}
  </div>
  <div class="jl-side">{badge(j, op)}{apply}</div>
</article>'''


def jobs_section(g):
    op, done = ordered(SEED)
    cards = ''.join(card(j) for j in op + done)
    reg = ''.join(f'''
      <div class="card jb-reg"><h3>{E(n)}</h3><p>{E(d)}</p><p class="jb-reg-sal">{E(s)}</p>
        <a class="jb-link" href="#ung-tuyen"{apply_attrs('', 'Vị trí thường xuyên: ' + n, pos)} data-track="job_apply">Ứng tuyển vị trí này →</a></div>'''
                  for n, pos, d, s in REGULAR)
    seed = json.dumps(SEED, ensure_ascii=False).replace('</', '<\\/')
    return f'''<section id="viec-dang-tuyen" class="on-light bg-paper py-16 lg:py-20" aria-labelledby="vdt-title">
  <div class="shell">
    <div class="jl-head">
      <h2 id="vdt-title" class="t-h2 text-shutter">Việc đang tuyển</h2>
      <p class="jl-count" data-jobs-count>{len(op)} việc đang tuyển</p>
    </div>
    <p class="mt-3 max-w-[60ch] text-ink-soft">Bấm vào tin để xem chi tiết (mở tab mới). Nút <b>Ứng tuyển</b> mở form chọn sẵn vị trí, chị em chỉ cần điền 2 phút.</p>
    <div class="jl-list" data-jobs-list>{cards}
    </div>
    <script type="application/json" id="jobs-seed">{seed}</script>
  </div>
</section>
<section id="vi-tri" class="on-light bg-linen py-20 lg:py-24" aria-labelledby="vt-title">
  <div class="shell">
    <h2 id="vt-title" class="t-h2 text-shutter">Vị trí tuyển thường xuyên</h2>
    <p class="mt-4 max-w-[60ch] text-ink-soft">Chưa thấy tin phù hợp? Gửi hồ sơ theo vị trí, Elite Helpers giới thiệu khi có gia đình đúng kinh nghiệm và khu vực của chị em.</p>
    <div class="cards c3">{reg}
    </div>
  </div>
</section>'''


def tabs(cur):
    cur_attr = ' aria-current="page"'
    a = lambda href, label, k: f'<a href="{href}"{cur_attr if k == cur else ""}>{label}</a>'
    return f'<nav class="td-tabs" aria-label="Mục tuyển dụng">{a("/tuyen-dung", "Việc đang tuyển", "jobs")}{a("/tin-tuc", "Tin tức", "news")}</nav>'


def detail_page(g):
    """/viec-lam/?ma=…: khung trang, app.js dựng nội dung tin từ Apps Script (dự phòng: dữ liệu SEED)."""
    path = '/viec-lam'
    crumbs = [('Trang chủ', '/'), ('Tuyển dụng', '/tuyen-dung'), ('Chi tiết tin', None)]
    seed = json.dumps(SEED, ensure_ascii=False).replace('</', '<\\/')
    main = f'''<section id="top" class="on-dark relative overflow-hidden bg-lacquer text-paper" aria-labelledby="pg-title">
  <div class="shell relative pb-14 pt-32 lg:pb-16 lg:pt-40" data-job-hero>
    {g['crumbs_html'](crumbs)}
    <span class="eyebrow" data-job-eyebrow>Tin tuyển dụng</span>
    <h1 id="pg-title" class="t-display mt-4 jd-title" data-job-title>Đang tải tin tuyển dụng…</h1>
    {__import__('content').PLEDGE_CHIP}
    <div data-job-top></div>
  </div>
</section>
<article class="on-light bg-paper py-12 lg:py-16 jb-detail">
  <div class="shell"><div class="jd-wrap" data-job-body>
    <noscript><p>Vui lòng bật JavaScript để xem tin, hoặc xem <a href="/tuyen-dung">danh sách việc đang tuyển</a>.</p></noscript>
  </div></div>
  <script type="application/json" id="jobs-seed">{seed}</script>
</article>'''
    ld = {'@context': 'https://schema.org', '@graph': [g['crumbs_ld'](crumbs, path)]}
    return 'viec-lam.html', path, g['page']('Tin tuyển dụng | Elite Helpers', 'Chi tiết tin tuyển dụng giúp việc, bảo mẫu, chăm sóc người già tại Hà Nội. Ứng tuyển online 2 phút, không thu phí người lao động.', path, main, ld)


def redirect_page(g, slug, ma):
    to = f'/viec-lam/?ma={ma}'
    html_ = f'''<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><meta name="robots" content="noindex">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tin tuyển dụng {ma} | Elite Helpers</title>
<link rel="canonical" href="{g['SITE']}{to}">
<meta http-equiv="refresh" content="0; url={to}">
<script>location.replace({json.dumps(to)}+location.hash)</script>
</head><body><p>Tin đã chuyển sang <a href="{to}">trang mới</a>.</p></body></html>
'''
    return slug + '.html', '/' + slug, html_


def all_jobs(g):
    return [detail_page(g)] + [redirect_page(g, s, m) for s, m in OLD_SLUGS.items()]


def seed_json():
    return json.dumps(SEED, ensure_ascii=False)
