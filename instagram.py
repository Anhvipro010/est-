

import os, sys, time, json, re, datetime
from typing import Dict, Any, Optional, Callable


try:
    from curl_cffi import requests as _req  
    CURL_CFFI = True


    try:
        SESSION = _req.Session(impersonate="safari_ios_17_5")
        _chosen = "safari_ios"
    except Exception:
   
        IOS_IMPERSONATES = [
            "safari_ios_17_5",
            "safari_ios_17_4",
            "safari_ios_17_2",
            "safari_ios_16_5",
            "safari_ios_15_6",
        ]
        SESSION = None
        _chosen = None
        for cand in IOS_IMPERSONATES:
            try:
                SESSION = _req.Session(impersonate=cand)  
                _chosen = cand
                break
            except Exception:
                continue
        if SESSION is None:

            SESSION = _req.Session(impersonate="chrome124")
            _chosen = "chrome124"

    print(f"[i] curl_cffi enabled — impersonate = {_chosen}")

except Exception:
    import requests as _req                  # pip install requests
    CURL_CFFI = False
    SESSION = _req.Session()
    print("[i] curl_cffi not available — falling back to requests")

CLIENT = {
    "platform": "web",
    "version": "2025.10.19",
    "build":   "9001",
}
GOLIKE_BASE = "https://gateway.golike.net"
T_HEADER    = "VFZSak1rMUVaM2RPZW1NMFRXYzlQUT09"  # T ngắn bạn dùng

UA_DESKTOP = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
UA_MOBILE  = "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36"
current_UA = UA_DESKTOP  # chỉ dùng nếu KHÔNG impersonate


def banner():
    os.system("cls" if os.name == "nt" else "clear")
    print("\033[1;36m" + "═" * 63)
    print("\033[1;36m██╗███╗   ██╗███████╗████████╗ █████╗  ██████╗ ██████╗  █████╗ ███╗   ███╗")
    print("\033[1;36m██║████╗  ██║██╔════╝╚══██╔══╝██╔══██╗██╔════╝ ██╔══██╗██╔══██╗████╗ ████║")
    print("\033[1;36m██║██╔██╗ ██║███████╗   ██║   ███████║██║  ███╗██████╔╝███████║██╔████╔██║")
    print("\033[1;36m██║██║╚██╗██║╚════██║   ██║   ██╔══██║██║   ██║██╔══██╗██╔══██║██║╚██╔╝██║")
    print("\033[1;36m██║██║ ╚████║███████║   ██║   ██║  ██║╚██████╔╝██║  ██║██║  ██║██║ ╚═╝ ██║")
    print("\033[1;36m╚═╝╚═╝  ╚═══╝╚══════╝   ╚═╝   ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝     ╚═╝")
    print("\033[1;36m                    📷 INSTAGRAM TOOL 📷")
    print("\033[1;36m" + "═" * 63 + "\033[0m")

def info(msg):  print(f"\033[1;36m[i]\033[0m {msg}")
def ok(msg):    print(f"\033[1;32m[✔]\033[0m {msg}")
def warn(msg):  print(f"\033[1;33m[!]\033[0m {msg}")
def err(msg):   print(f"\033[1;31m[✖]\033[0m {msg}")


def make_headers(authorization: str, ua: str) -> Dict[str, str]:
    h = {
        "accept": "application/json, text/plain, */*",
        "accept-language": "vi,en-US;q=0.9,en;q=0.8",
        "origin": "https://app.golike.net",
        "referer": "https://app.golike.net/",
        "sec-ch-ua": '"Chromium";v="124", "Google Chrome";v="124", "Not-A.Brand";v="99"',
        "sec-ch-ua-mobile": "?1",               # iOS → mobile
        "sec-ch-ua-platform": '"iOS"',          # iOS
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "Authorization": authorization,
        "Content-Type": "application/json;charset=utf-8",
        "T": T_HEADER,
        "X-Requested-With": "XMLHttpRequest",
        "X-Client-Platform": CLIENT["platform"],
        "X-Client-Version":  CLIENT["version"],
        "X-Client-Build":    CLIENT["build"],
        "X-App-Version":     CLIENT["version"],
        "X-App-Build":       CLIENT["build"],
        "X-API-Version":     "2",
    }
    # nếu KHÔNG impersonate, set UA thủ công
    if not CURL_CFFI:
        h["user-agent"] = ua
    return h

def with_version_params(url: str) -> str:
    return url + ("&" if ("?" in url) else "?") + "v=2&version=2"


def set_cf_cookies_for(domain: str, cf_clearance: str, cf_bm: str = None):
    SESSION.cookies.set("cf_clearance", cf_clearance, domain=domain)
    if cf_bm:
        SESSION.cookies.set("__cf_bm", cf_bm, domain=domain)


def http_request_json(method: str, url: str, headers: Dict[str, str], payload: Optional[Any]=None, timeout: int=30) -> Dict[str, Any]:
    try:
        if method.upper() == "GET":
            r = SESSION.get(url, headers=headers, timeout=timeout, allow_redirects=True)
        else:
            data = payload if isinstance(payload, (str, bytes)) else json.dumps(payload) if payload is not None else None
            r = SESSION.request(method.upper(), url, headers=headers, data=data, timeout=timeout, allow_redirects=True)

        status = r.status_code
        raw = r.text or ""

        # Cloudflare bot page
        low = raw.lower()
        if status in (403, 503) and ("just a moment" in low or "cloudflare" in low or "cf-" in low or "cf-ray" in low):
            return {
                "status": status,
                "message": "Cloudflare bot protection (403/503) – dùng curl_cffi iOS impersonate hoặc thêm cf_clearance",
                "raw": raw[:1200],
            }

        try:
            j = r.json()
            if isinstance(j, dict) and "status" not in j:
                j["status"] = status
            return j if isinstance(j, dict) else {"status": status, "raw": raw, "message": "JSON not object"}
        except Exception:
            return {"status": status, "raw": raw, "message": "Phản hồi không phải JSON hợp lệ"}
    except Exception as e:
        return {"status": 0, "message": f"Không thể kết nối server: {e}"}

def bump_version_once_if_needed(res: Dict[str, Any], again: Callable[[], Dict[str, Any]]) -> Dict[str, Any]:
    msg = f"{res.get('message','')} {res.get('raw','')}".lower()
    if res.get("status") == 400 and ("phiên bản quá thấp" in msg or "version" in msg):
        CLIENT["version"] = datetime.datetime.now().strftime("%Y.%m.%d.%H%M%S")
        CLIENT["build"]   = str(int(CLIENT["build"]) + 1)
        return again()
    return res

def is_challenge_like(res: Dict[str, Any]) -> bool:
    raw = (res.get("raw") or "").lower()
    msg = (res.get("message") or "").lower()
    if "checkpoint_required" in raw or "challenge_required" in raw: return True
    if "captcha" in raw or "captcha" in msg: return True
    if res.get("status") == 429: return True
    if "verify" in raw and ("phone" in raw or "email" in raw): return True
    return False


def chonacc(headers: Dict[str,str]) -> Dict[str,Any]:
    url = with_version_params(f"{GOLIKE_BASE}/api/instagram-account")
    return http_request_json("GET", url, headers)

def nhannv(account_id: int, headers: Dict[str, str]) -> Dict[str, Any]:
    def _call():
        url = with_version_params(
            f"{GOLIKE_BASE}/api/advertising/publishers/instagram/jobs?instagram_account_id={account_id}&data=null"
        )
        return http_request_json("GET", url, headers)

    res = _call()
    return bump_version_once_if_needed(res, _call)

def hoanthanh(ads_id: int, account_id: int, headers: Dict[str,str]) -> Dict[str,Any]:
    url = f"{GOLIKE_BASE}/api/advertising/publishers/instagram/complete-jobs"
    payload = {"ads_id": int(ads_id), "account_id": int(account_id), "async": True, "data": None}
    return http_request_json("POST", url, headers, payload)

def baoloi(ads_id: int, object_id: Any, account_id: int, loai: str, headers: Dict[str,str]) -> Dict[str,Any]:
    _ = http_request_json("POST", f"{GOLIKE_BASE}/api/report/send", headers, {
        "description": "Báo cáo hoàn thành thất bại",
        "users_advertising_id": ads_id,
        "type": "ads",
        "provider": "instagram",
        "fb_id": account_id,
        "error_type": 6
    })
    return http_request_json("POST", f"{GOLIKE_BASE}/api/advertising/publishers/instagram/skip-jobs", headers, {
        "ads_id": ads_id,
        "object_id": object_id,
        "account_id": account_id,
        "type": loai
    })


# Instagram private

def clean_cookie(raw_cookie: str) -> Dict[str,str]:
    s = raw_cookie.replace("\n","").replace("\r","").replace("\t","").replace('"','')
    try:
        from urllib.parse import unquote
        s = unquote(s)
    except Exception:
        pass
    needed = {"sessionid", "csrftoken", "ds_user_id", "mid", "datr"}
    out = {}
    for part in s.split(";"):
        part = part.strip()
        if "=" in part:
            k,v = part.split("=",1)
            k = k.strip(); v = v.strip()
            if k in needed: out[k]=v
    return out

def cookie_string(cdict: Dict[str,str]) -> str:
    return "; ".join([f"{k}={v}" for k,v in cdict.items()])

def ig_headers_base(csrftoken: str, referer: str, cookie_str: str) -> Dict[str,str]:
    h = {
        "Accept": "*/*",
        "Accept-Language": "en-US,en;q=0.9",
        "X-CSRFToken": csrftoken,
        "X-IG-App-ID": "936619743392459",
        "X-Requested-With": "XMLHttpRequest",
        "Referer": referer,
        "Cookie": cookie_str
    }
    # chỉ set UA khi KHÔNG impersonate
    if not CURL_CFFI:
        h["User-Agent"] = current_UA
    return h

def ig_follow(username: str, cookie: str) -> Dict[str,Any]:
    c = clean_cookie(cookie)
    sessionid, csrftoken = c.get("sessionid",""), c.get("csrftoken","")
    if not sessionid or not csrftoken:
        return {"success": False, "message": "Cookie không hợp lệ"}

    ck = cookie_string(c)
    h = ig_headers_base(csrftoken, f"https://www.instagram.com/{username}/", ck)

    r1 = SESSION.get(f"https://www.instagram.com/api/v1/users/web_profile_info/?username={username}",
                     headers=h, timeout=15, verify=False, allow_redirects=True)
    if r1.status_code != 200:
        raw = r1.text or ""
        if "checkpoint_required" in raw.lower() or "challenge_required" in raw.lower():
            return {"success": False, "message": "Checkpoint/Challenge - cần verify", "raw": raw, "http": r1.status_code}
        return {"success": False, "message": f"Cookie hết hạn (HTTP {r1.status_code})", "raw": raw, "http": r1.status_code}

    data = r1.json()
    user_id = (data.get("data") or {}).get("user", {}).get("id")
    if not user_id:
        return {"success": False, "message": "Không tìm thấy user_id", "raw": r1.text}

    r2 = SESSION.post(f"https://www.instagram.com/api/v1/friendships/create/{user_id}/",
                      headers=h, timeout=15, verify=False, allow_redirects=True)
    try:
        j = r2.json()
    except Exception:
        j = {}
    if j.get("status") == "ok":
        return {"success": True, "message": "Follow thành công"}

    raw = r2.text or ""
    if "challenge_required" in raw.lower() or "checkpoint_required" in raw.lower():
        return {"success": False, "message": "Checkpoint/Challenge sau follow", "raw": raw}
    return {"success": False, "message": "Follow thất bại", "raw": raw}

def ig_like(shortcode: str, cookie: str) -> Dict[str,Any]:
    c = clean_cookie(cookie)
    sessionid, csrftoken = c.get("sessionid",""), c.get("csrftoken","")
    if not sessionid or not csrftoken:
        return {"success": False, "message": "Cookie không hợp lệ"}

    ck = cookie_string(c)
    h = ig_headers_base(csrftoken, f"https://www.instagram.com/p/{shortcode}/", ck)

    r1 = SESSION.get(f"https://www.instagram.com/p/{shortcode}/?__a=1&__d=dis",
                     headers=h, timeout=15, verify=False, allow_redirects=True)
    raw = r1.text or ""
    if r1.status_code != 200:
        if "challenge_required" in raw.lower() or "checkpoint_required" in raw.lower():
            return {"success": False, "message": "Checkpoint/Challenge khi lấy media_id", "raw": raw}
        return {"success": False, "message": f"Lỗi lấy media_id (HTTP {r1.status_code})", "raw": raw}

    try:
        j = r1.json()
    except Exception:
        j = {}
    media_id = (((j.get("items") or [{}])[0]) or {}).get("id")
    if not media_id:
        if "challenge_required" in raw.lower() or "checkpoint_required" in raw.lower():
            return {"success": False, "message": "Checkpoint/Challenge khi lấy media_id", "raw": raw}
        return {"success": False, "message": "Không lấy được media_id", "raw": raw}

    r2 = SESSION.post(f"https://www.instagram.com/api/v1/web/likes/{media_id}/like/",
                      headers=h, timeout=15, verify=False, allow_redirects=True)
    try:
        j2 = r2.json()
    except Exception:
        j2 = {}
    if j2.get("status") == "ok":
        return {"success": True, "message": "Like thành công"}

    raw2 = r2.text or ""
    if "challenge_required" in raw2.lower() or "checkpoint_required" in raw2.lower():
        return {"success": False, "message": "Checkpoint/Challenge sau like", "raw": raw2}
    return {"success": False, "message": "Like thất bại", "raw": raw2}


def normalize_job_type(t: str) -> str:
    t = (t or "").lower().strip()
    if "follow" in t: return "follow"
    if "like" in t:   return "like"
    if "comment" in t or t == "cmt": return "comment"
    return t or "like"

def extract_object_id(d: Dict[str,Any]) -> Optional[Any]:
    for k in ["object_id","media_id","post_id","user_id","id"]:
        v = d.get(k)
        if v not in (None, "", 0): return v
    return None


def main():
    global current_UA
    banner()
    
    # ⚙️ Bypass Cloudflare (cookie cf_clearance từ trình duyệt)
    set_cf_cookies_for("gateway.golike.net", "O_H5kLOOdIhKtZGOBMWae7KU6mMp2llVbwVKhTtUYlM-1760811590-1.2.1.1-RW3TM4zK0J_2y8Tu1ZnyEovIk38W_I2rckGbAQTyrOwChhnAOqd6o5gG96BSNME22YcDw0FZPNc6VjzfttZDqANYVpmTAC70D1Fdjq2SZxfyVZ9q3NLPC3F5ygUfeSnJVyg1BqvmcQn35cOueRqVi2jL4ipTU3eouIzI7djpMLCm82gBXTllvl91BKVwfsRalqeIS3N6.FA9nFIkuNJTIQ2V0FC60jnXn6_U528QfFw")
    
    print("[❣] Tool Instagram Golike - Auto Follow & Like")
    print("════════════════════════════════════════════════")
    print("1) Vào tool")
    print("2) Xoá Authorization hiện tại")

    while True:
        try:
            choice = int(input("Chọn (1/2): ").strip())
            if choice in (1,2): break
        except Exception:
            pass
        err("Lựa chọn không hợp lệ!")

    auth_file = "Authorization.txt"
    if choice == 2:
        if os.path.exists(auth_file):
            try:
                os.remove(auth_file); ok(f"Đã xoá {auth_file}")
            except Exception:
                err(f"Không thể xoá {auth_file}")
        else:
            warn(f"File {auth_file} không tồn tại")
        print("Nhập lại thông tin...")

    if not os.path.exists(auth_file):
        open(auth_file, "w").close()

    token = ""
    if os.path.exists(auth_file):
        token = (open(auth_file,"r",encoding="utf-8",errors="ignore").read() or "").strip()
    token = token.replace("\r","").replace("\n","").replace("\t","")
    if token.lower().startswith("bearer "):
        token = token[7:].strip()

    while not token:
        token = input("Nhập Authorization Golike: ").strip().replace("\r","").replace("\n","").replace("\t","")
        if token.lower().startswith("bearer "): token = token[7:].strip()
        if not token:
            err("Token trống!")
            continue
        open(auth_file,"w",encoding="utf-8").write(token)

    authorization = f"Bearer {token}"


    headers = make_headers(authorization, current_UA)

    info("Đang đăng nhập (chonacc)...")
    res = bump_version_once_if_needed(chonacc(headers), lambda: chonacc(headers))


    if res.get("status") in (403, 503) and "cloudflare" in (res.get("message","").lower()):
        err("Cloudflare bot page → đã dùng iOS impersonate. Nếu vẫn bị, nạp 'cf_clearance' từ trình duyệt.")
        raw = res.get("raw"); 
        if raw: print("\033[90m[RAW]\n", raw[:400], "\033[0m")


    if res.get("status") == 401 and not CURL_CFFI:
        warn("chonacc 401 (desktop UA) → thử UA mobile...")
        current_UA = UA_MOBILE
        headers = make_headers(authorization, current_UA)
        res = bump_version_once_if_needed(chonacc(headers), lambda: chonacc(headers))
        if res.get("status") == 401:
            err("401 tiếp tục — token có thể hết hạn / ràng buộc thiết bị. Lấy token mới và chạy lại.")
            raw = res.get("raw")
            if raw: print("\033[90m[RAW] ", raw[:400], "\033[0m")
            sys.exit(1)

    if res.get("status") != 200:
        err(f"chonacc lỗi: {res.get('status')}")
        print(res.get("message") or "")
        print((res.get("raw") or "")[:400])
        sys.exit(1)

    data = res.get("data") or []
    if not data:
        err("Không có Instagram account trên Golike.")
        sys.exit(1)

    banner()
    print("[❣] Tool Instagram Golike")
    print("════════════════════════════════════════════════")
    print("[❣] Danh sách acc Instagram:")
    for idx, acc in enumerate(data, start=1):
        print(f"[{idx}] @{acc.get('instagram_username')} | Hoạt động")
    print("════════════════════════════════════════════════")

    while True:
        try:
            sel = int(input("Chọn STT acc: ").strip())
            if 1 <= sel <= len(data): break
        except Exception:
            pass
        err("Số thứ tự không hợp lệ!")
    account = data[sel-1]
    username = account.get("instagram_username")
    account_id = int(account.get("id"))
    ok(f"Chọn acc: @{username}")

    print("════════════════════════════════════════════════")
    print(f"Nhập cookie Instagram cho @{username} (phải có sessionid & csrftoken):")
    cookie = ""
    while not cookie:
        cookie = input("Cookie: ").strip()
        if not cookie:
            err("Cookie trống!")
            continue

    # Params
    while True:
        try:
            delay = int(input("Delay giữa các job (giây): ").strip()); break
        except Exception:
            err("Sai định dạng số!")
    while True:
        l2 = input("Nhận tiền lần 2 nếu lần 1 fail? (y/n): ").strip().lower()
        if l2 in ("y","n"): break
        err("Chỉ nhập y hoặc n")
    lannhan = (l2 == "y")
    while True:
        try:
            doiacc = int(input("Số job fail để dừng (999 = không dừng): ").strip()); break
        except Exception:
            err("Nhập số hợp lệ!")
    print("════════════════════════════════════════════════")
    print("Chọn chế độ: 1=Follow | 2=Like | 3=Comment | 12=Follow+Like | 123=Follow+Like+Comment")
    modes_ok = {1,2,3,12,123}
    while True:
        try:
            chedo = int(input("Chọn: ").strip())
            if chedo in modes_ok: break
        except Exception:
            pass
        err("Chỉ 1,2,3,12,123")
    if chedo == 1: lam = ["follow"]
    elif chedo == 2: lam = ["like"]
    elif chedo == 3: lam = ["comment"]
    elif chedo == 12: lam = ["follow","like"]
    else: lam = ["follow","like","comment"]

    banner()
    print(f"[❣] Tool Instagram - Acc: @{username}")
    print("════════════════════════════════════════════════")
    print("|STT| Thời gian ┊ Status | Type Job | ID Acc | Xu | Tổng")

    tongxu = 0
    stt = 0
    jobfail = 0
    no_job = 0
    previous_link = None

    while True:
        try:
            print("\r[❣] Đang tìm nhiệm vụ...    ", end="")
            nv = bump_version_once_if_needed(nhannv(account_id, headers), lambda: nhannv(account_id, headers))

            if nv.get("status") != 200:
                print()
                err(f"API lỗi (status {nv.get('status')})")
                if is_challenge_like(nv):
                    warn("Server trả CAPTCHA/Challenge/429 — chờ nhẹ rồi thử lại.")
                    time.sleep(5)
                else:
                    time.sleep(5)
                continue

            job = nv.get("data") or {}
            if not job:
                no_job += 1
                t = time.strftime("%H:%M:%S")
                print(f"\r[{t}] Không có job — đợi 10s... (lần {no_job})   ", end="")
                if no_job >= 30:
                    print()
                    warn(f"Đã chờ {no_job} lần không có job.")
                    if input("Tiếp tục chờ? (y/n): ").strip().lower() != "y":
                        break
                    no_job = 0
                time.sleep(10)
                continue
            no_job = 0

            link = job.get("link") or ""
            if not link:
                warn("Job không có link → skip")
                ads_id = job.get("id")
                object_id = extract_object_id(job)
                loai = normalize_job_type(job.get("type"))
                if ads_id and object_id:
                    _ = bump_version_once_if_needed(baoloi(ads_id, object_id, account_id, loai, headers), lambda: baoloi(ads_id, object_id, account_id, loai, headers))
                time.sleep(2)
                continue

            if previous_link == link:
                warn("Job trùng link → skip")
                ads_id = job.get("id")
                object_id = extract_object_id(job)
                loai = normalize_job_type(job.get("type"))
                if ads_id and object_id:
                    _ = bump_version_once_if_needed(baoloi(ads_id, object_id, account_id, loai, headers), lambda: baoloi(ads_id, object_id, account_id, loai, headers))
                time.sleep(2)
                continue
            previous_link = link

            loai = normalize_job_type(job.get("type"))
            tien = int(job.get("prices") or 0)
            ads_id = int(job.get("id") or 0)

            if loai not in lam:
                warn(f"Bỏ qua job {loai}")
                object_id = extract_object_id(job)
                if ads_id and object_id:
                    _ = bump_version_once_if_needed(baoloi(ads_id, object_id, account_id, loai, headers), lambda: baoloi(ads_id, object_id, account_id, loai, headers))
                time.sleep(1)
                continue

            stt += 1
            t = time.strftime("%H:%M:%S")
            success = False

            if loai == "follow":
                m = re.search(r"instagram\.com/([^/?#]+)", link)
                if m:
                    target = m.group(1)
                    print(f"\r[{stt}] {t} ┊ Follow @{target} ...         ", end="")
                    r = ig_follow(target, cookie)
                    if is_challenge_like({"raw": r.get("raw",""), "status": r.get("http",0), "message": r.get("message","")}):
                        print()
                        err("Checkpoint/Challenge phát hiện — skip.")
                        object_id = extract_object_id(job)
                        if ads_id and object_id:
                            _ = bump_version_once_if_needed(baoloi(ads_id, object_id, account_id, loai, headers), lambda: baoloi(ads_id, object_id, account_id, loai, headers))
                        success = False
                    else:
                        success = bool(r.get("success"))
                        if not success:
                            print()
                            err(r.get("message","Thất bại"))

            elif loai == "like":
                m = re.search(r"instagram\.com/p/([^/?#]+)", link)
                if m:
                    shortcode = m.group(1)
                    print(f"\r[{stt}] {t} ┊ Like {shortcode} ...         ", end="")
                    r = ig_like(shortcode, cookie)
                    if is_challenge_like({"raw": r.get("raw",""), "status": r.get("http",0), "message": r.get("message","")}):
                        print()
                        err("Checkpoint/Challenge phát hiện — skip.")
                        object_id = extract_object_id(job)
                        if ads_id and object_id:
                            _ = bump_version_once_if_needed(baoloi(ads_id, object_id, account_id, loai, headers), lambda: baoloi(ads_id, object_id, account_id, loai, headers))
                        success = False
                    else:
                        success = bool(r.get("success"))
                        if not success:
                            print()
                            err(r.get("message","Thất bại"))

            elif loai == "comment":
                warn("Job comment chưa hỗ trợ — skip an toàn")
                object_id = extract_object_id(job)
                if ads_id and object_id:
                    _ = bump_version_once_if_needed(baoloi(ads_id, object_id, account_id, loai, headers), lambda: baoloi(ads_id, object_id, account_id, loai, headers))
                success = False

            # countdown
            for remain in range(delay, -1, -1):
                print(f"\r[❣] Instagram Tool |{remain}|   ", end="")
                time.sleep(0.15)
            print("\r" + " " * 40, end="\r")
            print("[❣] Nhận tiền lần 1...", end="\r")
            time.sleep(1)

            if success:
                hoan = bump_version_once_if_needed(hoanthanh(ads_id, account_id, headers), lambda: hoanthanh(ads_id, account_id, headers))
                if hoan.get("status") == 200:
                    tongxu += tien; jobfail = 0
                    print(f"| {stt:02d} | {t} | success     | {loai:7s} | {username:15s} | +{tien:4d} | {tongxu}")
                else:
                    if lannhan:
                        warn("Lần 1 fail → thử lần 2...")
                        hoan2 = bump_version_once_if_needed(hoanthanh(ads_id, account_id, headers), lambda: hoanthanh(ads_id, account_id, headers))
                        if hoan2.get("status") == 200:
                            tongxu += tien; jobfail = 0
                            print(f"| {stt:02d} | {t} | success(L2) | {loai:7s} | {username:15s} | +{tien:4d} | {tongxu}")
                        else:
                            jobfail += 1
                            err(f"Fail cả 2 lần | Fail: {jobfail}/{doiacc}")
                            object_id = extract_object_id(job)
                            if ads_id and object_id:
                                _ = bump_version_once_if_needed(baoloi(ads_id, object_id, account_id, loai, headers), lambda: baoloi(ads_id, object_id, account_id, loai, headers))
                    else:
                        jobfail += 1
                        err(f"Hoàn thành thất bại | Fail: {jobfail}/{doiacc}")
                        object_id = extract_object_id(job)
                        if ads_id and object_id:
                            _ = bump_version_once_if_needed(baoloi(ads_id, object_id, account_id, loai, headers), lambda: baoloi(ads_id, object_id, account_id, loai, headers))
            else:
                if loai != "comment":
                    jobfail += 1
                    err(f"Thực hiện job thất bại | Fail: {jobfail}/{doiacc}")
                    object_id = extract_object_id(job)
                    if ads_id and object_id:
                        _ = bump_version_once_if_needed(baoloi(ads_id, object_id, account_id, loai, headers), lambda: baoloi(ads_id, object_id, account_id, loai, headers))

            if doiacc != 999 and jobfail >= doiacc:
                err(f"Đã chạm giới hạn fail ({jobfail}). Dừng tool.")
                print(f"Tổng xu: {tongxu} | Tổng job: {stt}")
                break

            time.sleep(0.8)

        except KeyboardInterrupt:
            print("\nThoát bởi người dùng.")
            break
        except Exception as e:
            print()
            err(f"Lỗi: {e}")
            time.sleep(3)

    print("════════════════════════════════════════════════")
    ok("Tool đã kết thúc!")
    print(f"Tổng xu: {tongxu} | Tổng job: {stt}")

if __name__ == "__main__":
    main()
