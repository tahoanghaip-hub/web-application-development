"""Idempotent demo seed for a dedicated Compose QA project that uses Mailpit.

Only the public API is used for authors/novels/imports (register, Mailpit code,
verify, login, studio routes), and the project's built-in admin CLI (`python -m app.admin`)
is used inside the identity container for `demo-admin`.
Credentials come from environment variables or the git-ignored `.env.demo`.
Run it through ops/Seed-Demo.ps1, or directly after the stack is up.
"""
import argparse
import json
import os
import subprocess
import sys
import time
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlencode, urlparse
from uuid import NAMESPACE_URL, uuid5

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))


def load_local_config():
    path = ROOT / ".env.demo"
    if path.exists():
        for line in path.read_text(encoding="utf8").splitlines():
            key, sep, value = line.partition("=")
            if sep and not line.lstrip().startswith("#"):
                os.environ.setdefault(key.strip(), value.strip())
    os.environ.setdefault("TEST_URL", "http://127.0.0.1:" + os.environ.get("GATEWAY_PORT", "18083"))
    os.environ.setdefault("MAILPIT_URL", "http://127.0.0.1:" + os.environ.get("MAILPIT_PORT", "28083"))


load_local_config()
# Imported after the environment is ready: both modules read it at import time.
from api_smoke import BASE, Client  # noqa: E402
from mailbox_helpers import MAILPIT, mailbox, messages, read_code  # noqa: E402

PROJECT = os.environ.get("DEMO_PROJECT", "novelstudio-qa-demo")
DOMAIN = "example.com"  # example.test is rejected by the identity email validator (reserved name)
ADMIN_USERNAME = "demo-admin"
AUTHORS = [
    {"username": "demo-minhanh", "display": "Minh Anh", "password": "DEMO_PASSWORD_1"},
    {"username": "demo-quanghuy", "display": "Quang Huy", "password": "DEMO_PASSWORD_2"},
    {"username": "demo-thuytien", "display": "Thủy Tiên", "password": "DEMO_PASSWORD_3"},
]


def ch(title, content, draft=None, private=False):
    return {"title": title, "content": content, "draft": draft, "private": private}


NOVELS = [
    {"author": 0, "title": "Con đò sông Hương Mộng", "priority": "High", "status": "Pending", "days": 45,
     "visibility": "Public",
     "description": "Cô lái đò trẻ phát hiện mỗi chuyến sang sông lúc sương xuống đều chở thêm một hành khách không có bóng.",
     "chapters": [
         ch("Chuyến đò sương", "Sương xuống dày hơn mọi hôm. Lan chống sào rời bến thì thấy một người đàn ông ngồi sẵn ở mũi đò, áo ướt mà dưới chân không có bóng."),
         ch("Bản đồ bí mật", "Dưới ván đò Lan tìm thấy tấm bản đồ vẽ dòng sông chưa từng có. Chương này chỉ lưu trong bản thảo riêng của tác giả.", private=True)]},
    {"author": 0, "title": "Lữ khách trong gương", "priority": "Medium", "status": "Pending", "days": 60,
     "visibility": "Public",
     "description": "Chiếc gương cũ ở tiệm đồ cổ cho Minh nhìn thấy cuộc đời của một người lữ khách sống ở thế kỷ trước.",
     "chapters": [
         ch("Tấm gương khắc hoa sen", "Minh lau lớp bụi trên mặt gương và thấy phía sau lưng mình là một ga tàu lạ.",
            draft="BẢN NHÁP MỚI: Minh quyết định đập vỡ gương, nhưng câu chuyện chưa được chốt nên chưa công khai."),
         ch("Ga tàu không tên", "Người lữ khách đưa cho Minh một tấm vé đi về năm một nghìn chín trăm ba mươi.")]},
    {"author": 0, "title": "Mùa mưa ở phố cổ", "priority": "Low", "status": "Done", "days": 30,
     "visibility": "Public",
     "description": "Những ngày mưa kéo dài ở phố cổ gắn kết ba người bán hàng rong có chung một bí mật nhỏ.",
     "chapters": [ch("Hiên nhà bà Sáu", "Mưa đổ ba ngày liền. Cả phố co lại dưới hiên nhà bà Sáu, nơi nồi chè đậu xanh vẫn bốc khói.")]},
    {"author": 0, "title": "Người giữ hải đăng Cồn Sương", "priority": "High", "status": "Pending", "days": 90,
     "visibility": "Public",
     "description": "Ông Tám giữ ngọn hải đăng cuối cùng ngoài khơi và nhận ra ánh đèn của mình đang trả lời một tín hiệu từ biển.",
     "chapters": [
         ch("Ngọn đèn đêm bão", "Đêm bão, đèn hải đăng chớp ba lần dù ông Tám chưa hề chạm vào công tắc."),
         ch("Tín hiệu từ đáy biển", "Máy thu cũ rè lên một giai điệu ru con mà ông chỉ từng nghe vợ hát."),
         ch("Con tàu trở về", "Sáng hôm sau một con tàu gỗ cập bến, trên boong là những người đã mất tích suốt ba mươi năm.")]},
    {"author": 1, "title": "Thư gửi cánh đồng muối", "priority": "Medium", "status": "Pending", "days": 50,
     "visibility": "Public",
     "description": "Người đưa thư già mang đến cánh đồng muối những lá thư gửi cho những người chưa từng tồn tại.",
     "chapters": [
         ch("Lá thư đầu tiên", "Bác Hai mở túi thư và thấy phong bì ghi tên một diêm dân mà cả xã không ai nhận ra."),
         ch("Nét chữ quen thuộc", "Bác nhận ra nét chữ ấy chính là của mình thời còn trẻ.")]},
    {"author": 1, "title": "Quán trà dưới chân đèo", "priority": "Low", "status": "Pending", "days": 40,
     "visibility": "Public",
     "description": "Mỗi lữ khách dừng chân ở quán trà dưới chân đèo đều để lại một câu chuyện và mang đi một câu chuyện khác.",
     "chapters": [ch("Ấm trà đầu ngày", "Bà chủ quán pha ấm trà đầu tiên khi trời còn tối. Hôm nay có một người khách lạ ngồi chờ từ lúc gà chưa gáy.")]},
    {"author": 1, "title": "Kỵ sĩ giấy và con rồng mực", "priority": "High", "status": "Pending", "days": 75,
     "visibility": "Public",
     "description": "Trong cuốn vở của cậu học trò, kỵ sĩ giấy phải ngăn con rồng mực nuốt hết những trang truyện chưa viết.",
     "chapters": [
         ch("Trang vở thứ nhất", "Kỵ sĩ giấy bước ra từ nét bút chì, áo giáp còn thơm mùi vở mới."),
         ch("Hơi thở của rồng mực", "Con rồng phun ra những vệt mực loang, xóa sạch từng con chữ trên đường đi."),
         ch("Trang cuối cùng", "Cậu bé cầm bút viết thêm một câu, và kỵ sĩ giấy có thêm một thanh kiếm.")]},
    {"author": 2, "title": "Chuyến tàu đêm đi Lam Sơn", "priority": "Medium", "status": "Pending", "days": 55,
     "visibility": "Public",
     "description": "Chuyến tàu đêm cuối tuần chở một nhóm người xa lạ, mỗi người đều giấu lý do thật sự để tới Lam Sơn.",
     "chapters": [
         ch("Toa số bốn", "Chiếc đèn trần chập chờn chiếu lên bảy gương mặt im lặng."),
         ch("Ga nhỏ giữa rừng", "Tàu dừng ở ga không có trong lịch trình và một cụ già bước lên với chiếc hộp gỗ.")]},
    {"author": 2, "title": "Vườn mận của bà Tư", "priority": "Low", "status": "Done", "days": 35,
     "visibility": "Public",
     "description": "Mùa mận chín, những đứa cháu về quê và hiểu thêm về người bà đã giữ cả khu vườn nhiều năm một mình.",
     "chapters": [ch("Mùa mận chín", "Cả nhà rủ nhau hái mận từ sớm. Bà Tư đứng dưới gốc cây, cười móm mém đếm từng rổ.")]},
    {"author": 2, "title": "Thành phố nổi trên mây", "priority": "High", "status": "Pending", "days": 100,
     "visibility": "Public",
     "description": "Ở thành phố nổi trên mây, cô thợ sửa đồng hồ phát hiện thời gian của cả thành phố đang chạy chậm dần.",
     "chapters": [
         ch("Đồng hồ ngừng đập", "Tiếng chuông trên tháp chính trễ mất bảy giây so với hôm qua."),
         ch("Tầng dưới của mây", "Cô theo sợi dây xích xuống tầng thấp nhất, nơi bánh răng khổng lồ đang gỉ."),
         ch("Chiếc chìa khóa đồng", "Người thợ già trao cho cô chiếc chìa khóa có thể lên dây cho cả thành phố.")]},
]

PAGINATION_MARKER = "[Demo Phân trang]"
PAGINATION_SPECS = [
    ("Nhật ký sân ga cũ — Tập 01 (Phân trang)", "Low", "Pending", "2026-12-11", "2025-11-01T08:00:00+07:00",
     "Tác phẩm riêng tư lưu giữ hồi ức sân ga chiều cuối thu để kiểm thử phân trang.", "Chuyến tàu cuối ngày",
     "Khách đợi tàu thưa dần khi đèn vàng trên mái tôn bắt đầu bật sáng."),
    ("Ngọn gió qua đồi thông — Tập 02 (Phân trang)", "Medium", "Pending", "2026-12-12", "2025-11-02T08:00:00+07:00",
     "Bản thảo riêng tư về người họa sĩ vẽ lại tiếng gió trên triền đồi cao nguyên.", "Xưởng vẽ sườn đồi",
     "Giá vẽ đặt sát cửa sổ mở toang đón mùi nhựa thông sau cơn mưa ngắn."),
    ("Bức thư dưới hiên nhà — Tập 03 (Phân trang)", "High", "Done", "2026-12-13", "2025-11-03T08:00:00+07:00",
     "Câu chuyện riêng tư xoay quanh phong thư cũ được giấu sau tấm lịch gỗ.", "Phong thư màu ngà",
     "Mép phong bì đã ố vàng nhưng nét mực tím bên trong vẫn còn nguyên vẹn."),
    ("Quán sách cuối hẻm nhỏ — Tập 04 (Phân trang)", "Low", "Done", "2026-12-14", "2025-11-04T08:00:00+07:00",
     "Những trang ghi chép riêng tư trong tiệm sách cũ chỉ mở cửa sau sáu giờ tối.", "Kệ sách tầng gác",
     "Cuốn sổ mượn sách ghi tên một người đọc chưa từng trả lại tập thơ mùa hạ."),
    ("Chuyến xe buýt rạng sáng — Tập 05 (Phân trang)", "Medium", "Pending", "2026-12-15", "2025-11-05T08:00:00+07:00",
     "Tác phẩm riêng tư kể về những hành khách đi làm sớm trên tuyến xe ven sông.", "Bến đầu tiên",
     "Bác tài xế đặt bình trà nóng bên cạnh vô lăng khi thành phố còn ngái ngủ."),
    ("Mảnh ghép đồng hồ cũ — Tập 06 (Phân trang)", "High", "Pending", "2026-12-16", "2025-11-06T08:00:00+07:00",
     "Hồ sơ bản thảo riêng tư của người thợ sửa đồng hồ tìm lại bánh răng bị thất lạc.", "Chiếc hộp nhung xanh",
     "Trong ngăn kéo thứ ba có một mặt đồng hồ không đánh số giờ."),
    ("Hành lang ánh trăng — Tập 07 (Phân trang)", "Medium", "Done", "2026-12-17", "2025-11-07T08:00:00+07:00",
     "Truyện ngắn riêng tư về dãy hành lang tập thể cũ mỗi đêm trăng rằm.", "Ánh sáng qua ô cửa",
     "Tiếng bước chân khẽ vang lên từ cầu thang gỗ cuối hành lang."),
]


def build_pagination_payload():
    payload = []
    for idx, (title, priority, status, deadline, created_at, desc, chap_title, content) in enumerate(PAGINATION_SPECS, start=1):
        payload.append({
            "id": f"demo-pagination-{idx:02d}",
            "title": title,
            "description": f"{PAGINATION_MARKER} {desc}",
            "deadline": deadline,
            "priority": priority,
            "status": status,
            "visibility": "Public",  # Intentionally set to prove /import always forces Private
            "createdAt": created_at,
            "chapters": [{
                "chapterId": f"demo-pagination-ch-{idx:02d}",
                "chapterTitle": chap_title,
                "status": "Published",  # Intentionally set to prove /import always forces Draft
                "versions": [{
                    "versionId": f"demo-pagination-v-{idx:02d}",
                    "content": content,
                    "commitMessage": "Nhập từ bản sao lưu demo phân trang",
                    "timestamp": created_at,
                }],
            }],
        })
    return payload


def fail(message):
    raise SystemExit("ERROR: " + message)


def docker(*args, input_text=None):
    payload = None if input_text is None else input_text.encode("utf-8")
    result = subprocess.run(
        ["docker", *args],
        input=payload,
        capture_output=True,
        check=True,
    )
    return result.stdout.decode("utf-8", errors="replace").strip()


def service_container(service):
    ids = docker("ps", "-q", "--filter", f"label=com.docker.compose.project={PROJECT}",
                 "--filter", f"label=com.docker.compose.service={service}").split()
    if len(ids) != 1:
        fail(f"project {PROJECT!r} has no running {service} container. Start it with ops/Seed-Demo.ps1.")
    return ids[0]


def published_port(container, internal):
    return int(docker("port", container, internal).splitlines()[0].rsplit(":", 1)[1])


def guard():
    """Refuse to touch anything that is not the dedicated Mailpit demo project."""
    if not (PROJECT == "novelstudio-qa-demo" or PROJECT.startswith("novelstudio-qa-demo-")):
        fail(f"{PROJECT!r} is not a dedicated demo project (expected 'novelstudio-qa-demo' or 'novelstudio-qa-demo-*').")
    if PROJECT in {"novelstudio", "novelstudio-preview"}:
        fail(f"{PROJECT!r} is protected and cannot be seeded.")
    mounts = json.loads(docker("inspect", "--format", "{{json .Mounts}}", service_container("db")))
    pg_volumes = [m.get("Name", "") for m in mounts if m.get("Destination") == "/var/lib/postgresql/data"]
    if not pg_volumes or any(v in {"novelstudio_pgdata", "novelstudio-preview_pgdata"} for v in pg_volumes):
        fail(f"db volume {pg_volumes!r} is not isolated for demo seeding. Refusing to run.")
    env = dict(item.split("=", 1) for item in
               json.loads(docker("inspect", "--format", "{{json .Config.Env}}", service_container("identity"))))
    if env.get("SMTP_HOST") != "mailpit" or env.get("SMTP_SECURITY") != "plain" or env.get("SMTP_USERNAME"):
        fail("identity in this project does not send to Mailpit (SMTP_HOST/SECURITY/USERNAME). Refusing to run.")
    if env.get("COOKIE_SECURE", "false").lower() == "true":
        fail("identity uses Secure cookies, which is not the local QA setup. Refusing to run.")
    if published_port(service_container("gateway"), "80/tcp") != urlparse(BASE).port:
        fail("TEST_URL does not point to this project's gateway.")
    if published_port(service_container("mailpit"), "8025/tcp") != urlparse(MAILPIT).port:
        fail("MAILPIT_URL does not point to this project's Mailpit.")
    mailbox("info")
    print(f"GUARD ok: project={PROJECT} volume={pg_volumes[0]} gateway={BASE} mailpit={MAILPIT} (SMTP -> mailpit:1025, plain)")


def ensure_account(spec):
    password = os.environ.get(spec["password"])
    if not password:
        fail(f"{spec['password']} is not set (see .env.demo).")
    email = f"{spec['username']}@{DOMAIN}"
    client = Client()
    credentials = {"username": email, "password": password}
    result = client.auth("/login", "POST", credentials, (200, 401))
    if "id" in result:
        created = False
    else:
        registration = {"username": spec["username"], "email": email, "password": password}
        known = len(messages(email))
        for attempt in range(2):
            challenge = client.auth("/register", "POST", registration, (202, 409, 422, 429))
            if "requestId" in challenge:
                break
            if attempt == 0 and str(challenge.get("detail", "")).startswith("Vui lòng chờ"):
                print(f"  {email}: waiting 61 s before registering again ({challenge.get('detail')})")
                time.sleep(61)
                continue
            fail(f"cannot register {email}: {challenge.get('detail')}. If the account exists with another "
                 "password, check .env.demo or use a separate trial project.")
        code = read_code(email, known + 1)
        client.auth("/register/verify", "POST", {"requestId": challenge["requestId"], "code": code}, 201)
        result = client.auth("/login", "POST", credentials)
        created = True
    if result["displayName"] != spec["display"]:
        result = client.auth("/me", "PATCH", {"displayName": spec["display"]})
    print(f"  account {email}: {'registered and verified' if created else 'already exists'}")
    return client


def list_all_novels(client):
    items = []
    page = 1
    while True:
        data = client.studio("/novels?" + urlencode({"page": page, "size": 100}))
        items.extend(data["items"])
        if page * 100 >= data["total"] or not data["items"]:
            return items, data["total"]
        page += 1


def find_novel(client, title):
    page = 1
    while True:
        data = client.studio("/novels?" + urlencode({"page": page, "size": 100, "keyword": title}))
        for item in data["items"]:
            if item["title"] == title:
                return item["id"]
        if page * 100 >= data["total"]:
            return None
        page += 1


def request_id(title, chapter, label):
    return str(uuid5(NAMESPACE_URL, f"novelstudio-demo/{title}/{chapter}/{label}"))


def save(client, path, title, chapter, label, content, message):
    return client.studio(path + "/versions", "POST", {
        "content": content, "commitMessage": message, "requestId": request_id(title, chapter, label)}, 201)


def ensure_novel(client, spec):
    nid = find_novel(client, spec["title"])
    desired_visibility = spec.get("visibility", "Private")
    created = nid is None
    updated_visibility = False
    if created:
        nid = client.studio("/novels", "POST", {
            "title": spec["title"],
            "description": spec["description"],
            "priority": spec["priority"],
            "status": spec["status"],
            "deadline": str(date.today() + timedelta(days=spec["days"])),
            "visibility": desired_visibility,
        }, 201)["id"]
    novel = client.studio("/novels/" + nid)
    if not created and novel.get("visibility") != desired_visibility:
        client.studio("/novels/" + nid, "PUT", {
            "title": novel["title"],
            "description": novel["description"],
            "priority": novel["priority"],
            "status": novel["status"],
            "deadline": novel["deadline"],
            "visibility": desired_visibility,
        })
        updated_visibility = True
    existing = {c["chapterTitle"]: c["chapterId"] for c in novel["chapters"]}
    for item in spec["chapters"]:
        cid = existing.get(item["title"])
        if cid is None:
            cid = client.studio(f"/novels/{nid}/chapters", "POST", {"chapterTitle": item["title"]}, 201)["chapterId"]
        path = f"/novels/{nid}/chapters/{cid}"
        version = save(client, path, spec["title"], item["title"], "main", item["content"], "Bản thảo demo")
        if not item["private"] and not version["published"]:
            client.studio(f"{path}/versions/{version['versionId']}/publish", "PUT")
        if item["draft"]:
            save(client, path, spec["title"], item["title"], "newer-draft", item["draft"], "Bản nháp mới hơn")
    return created, updated_visibility


def verify_as_guest(clients):
    guest = Client()
    public = {book["title"]: book for book in guest.studio("/public")}
    discover = guest.studio("/public/discover")
    assert discover["totalPublic"] == len(NOVELS), f"expected {len(NOVELS)} public novels, got {discover['totalPublic']}"
    published = 0
    for spec in NOVELS:
        book = public.get(spec["title"])
        assert book, "missing on home page: " + spec["title"]
        visible = {c["chapterTitle"]: c for c in book["chapters"]}
        expected = [c for c in spec["chapters"] if not c["private"]]
        assert set(visible) == {c["title"] for c in expected}, (spec["title"], sorted(visible))
        for item in expected:
            versions = visible[item["title"]]["versions"]
            assert len(versions) == 1 and versions[0]["content"] == item["content"], item["title"]
            assert "commitMessage" not in versions[0]
            published += 1
        for item in spec["chapters"]:
            if item["private"]:
                assert item["title"] not in visible and item["content"] not in json.dumps(book, ensure_ascii=False)
            if item["draft"]:
                assert item["draft"] not in json.dumps(book, ensure_ascii=False)
    author_totals = []
    for index, client in enumerate(clients):
        items, total = list_all_novels(client)
        assert total == len(items), (index, total, len(items))
        titles = [item["title"] for item in items]
        wanted_specs = [n for n in NOVELS if n["author"] == index]
        for spec in wanted_specs:
            assert titles.count(spec["title"]) == 1, f"duplicate or missing {spec['title']!r} for author {index}"
        if index != 0:
            assert total == len(wanted_specs), f"unexpected novel count {total} for author {index}"
        else:
            assert total >= len(wanted_specs), f"missing novels for author {index}: {total}"
        author_totals.append(total)
    return len(public), published, author_totals


def ensure_pagination_novels(minhanh_client):
    payload = build_pagination_payload()
    expected_titles = {item["title"] for item in payload}
    items, _ = list_all_novels(minhanh_client)
    existing_pag = [
        item for item in items
        if item["title"] in expected_titles or PAGINATION_MARKER in item.get("description", "")
    ]
    existing_titles = {item["title"] for item in existing_pag}
    missing = [item for item in payload if item["title"] not in existing_titles]
    imported_count = 0
    if missing:
        result = minhanh_client.studio("/import", "POST", missing, 200)
        imported_count = result.get("count", 0)
        assert not result.get("duplicate") and imported_count == len(missing), result
    items_after, total_after = list_all_novels(minhanh_client)
    pag_after = [
        item for item in items_after
        if item["title"] in expected_titles or PAGINATION_MARKER in item.get("description", "")
    ]
    assert len(pag_after) == len(payload), f"expected {len(payload)} pagination novels, got {len(pag_after)}"
    for item in pag_after:
        assert item["visibility"] == "Private", f"pagination novel must stay Private: {item['title']}"
        assert item["publishedChapterCount"] == 0, f"pagination novel must not publish chapters: {item['title']}"
    assert total_after == 4 + len(payload), f"expected 11 novels for demo-minhanh, got {total_after}"
    print(f"  pagination novels (demo-minhanh): {imported_count} imported via JSON, "
          f"{len(payload) - imported_count} already present (total={total_after})")
    return imported_count, total_after


def ensure_admin():
    password = os.environ.get("DEMO_ADMIN_PASSWORD")
    if not password:
        fail("DEMO_ADMIN_PASSWORD is not set (see .env.demo).")
    client = Client()
    result = client.auth("/login", "POST", {"username": ADMIN_USERNAME, "password": password}, (200, 401))
    if "id" in result:
        created = False
    else:
        container = service_container("identity")
        docker("exec", "-i", container, "python", "-m", "app.admin", input_text=f"{ADMIN_USERNAME}\n{password}\n")
        result = client.auth("/login", "POST", {"username": ADMIN_USERNAME, "password": password}, 200)
        created = True
    assert result["role"] == "Admin", result
    users = client.auth("/users", "GET")
    assert any(u["username"] == ADMIN_USERNAME and u["role"] == "Admin" for u in users)
    print(f"  account {ADMIN_USERNAME}: {'created via app.admin' if created else 'already exists'} (users={len(users)})")
    return client


def main():
    parser = argparse.ArgumentParser(description="Idempotent demo seed for NovelStudio QA demo.")
    parser.add_argument("--public-only", action="store_true",
                        help="Only seed/verify the 10 public demo novels without adding the 7 pagination novels.")
    args = parser.parse_args()

    guard()
    clients = [ensure_account(spec) for spec in AUTHORS]
    made = 0
    updated_vis = 0
    for spec in NOVELS:
        c, u = ensure_novel(clients[spec["author"]], spec)
        made += int(c)
        updated_vis += int(u)
    print(f"  public demo novels: {made} created, {len(NOVELS) - made} already present, {updated_vis} updated to Public")

    total, chapters, author_totals = verify_as_guest(clients)
    print(f"PASS guest sees all {len(NOVELS)} demo novels ({total} public in project, {chapters} public chapters); "
          f"author totals={author_totals}; private chapter hidden; published version shown instead of newer draft")

    if not args.public_only:
        ensure_pagination_novels(clients[0])
        total, chapters, author_totals = verify_as_guest(clients)
        assert author_totals == [11, 3, 3], f"unexpected author totals after pagination: {author_totals}"
        print(f"PASS after pagination: public={total}, author totals={author_totals}")

    ensure_admin()
    print("Home page: " + BASE + "/index.html")
    print("Mailpit:   " + MAILPIT)


if __name__ == "__main__":
    main()
