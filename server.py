import http.server
import socketserver
import json
import urllib.request
import urllib.parse
import re
import ssl
import http.cookiejar
import logging
import os
import base64

PORT = 8080

log_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bastion_tool.log')
logging.basicConfig(
    filename=log_file_path,
    level=logging.DEBUG,
    format='%(asctime)s - [%(levelname)s] - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

HTML_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'index.html')


def unlock_bastion_user(host, admin_user, admin_pass, target_user):
    logging.info("=" * 60)
    logging.info(f"START UNLOCK PROCESS for user '{target_user}' on host '{host}'")

    base_url = host.strip().rstrip('/')
    if not base_url.startswith("http://") and not base_url.startswith("https://"):
        base_url = f"https://{base_url}"
    logging.debug(f"Base URL: {base_url}")

    credentials = f"{admin_user}:{admin_pass}"
    encoded_credentials = base64.b64encode(credentials.encode("utf-8")).decode("utf-8")
    logging.debug(f"Credentials encoded (admin_user: {admin_user})")

    cookie_jar = http.cookiejar.CookieJar()
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    opener = urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(cookie_jar),
        urllib.request.HTTPSHandler(context=ctx)
    )
    logging.debug("SSL verify_mode=NONE set.")

    def make_request(method, endpoint, extra_headers=None, data=None):
        url = f"{base_url}{endpoint}"
        req = urllib.request.Request(url, method=method, data=data)
        req.add_header("Accept", "*/*")
        req.add_header("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")

        if extra_headers:
            for k, v in extra_headers.items():
                req.add_header(k, v)

        safe_headers = dict(req.headers)
        if 'Authorization' in safe_headers:
            safe_headers['Authorization'] = 'Basic ****'
        logging.debug(f"--> {method} {url}")
        logging.debug(f"Request Headers: {safe_headers}")
        if data:
            logging.debug(f"Request Body: {data}")

        try:
            with opener.open(req, timeout=15) as resp:
                status = resp.getcode()
                resp_headers = dict(resp.headers)
                body = resp.read().decode("utf-8")
                logging.debug(f"<-- Status: {status}")
                logging.debug(f"Response Headers: {resp_headers}")
                logging.debug(f"Response Body (len={len(body)}): {body[:5000]}{'...' if len(body)>5000 else ''}")
                return status, body
        except urllib.error.HTTPError as e:
            status = e.code
            resp_headers = dict(e.headers)
            error_body = e.read().decode("utf-8")
            logging.error(f"<-- HTTP Error {status} for {method} {url}")
            logging.error(f"Error Response Headers: {resp_headers}")
            logging.error(f"Error Body (len={len(error_body)}): {error_body[:5000]}{'...' if len(error_body)>5000 else ''}")
            return status, error_body
        except urllib.error.URLError as e:
            logging.error(f"<-- URL Error for {method} {url}: {e.reason}")
            return None, str(e.reason)
        except Exception as e:
            logging.exception(f"<-- Unexpected error for {method} {url}: {e}")
            return None, str(e)

    try:
        logging.info("Step 1: POST /api with Basic Auth")
        status, _ = make_request("POST", "/api",
                                 extra_headers={"Authorization": f"Basic {encoded_credentials}"})
        if status is None or not (200 <= status < 300):
            logging.error(f"Auth failed, status {status}")
            return False, f"Authentication failed (HTTP {status}). Check credentials."

        logging.info("Step 2: GET /api/otp")
        status_otp, otp_body = make_request("GET", "/api/otp")
        if status_otp is None or not (200 <= status_otp < 300):
            logging.error(f"OTP request failed, status {status_otp}")
            return False, f"OTP request failed (HTTP {status_otp})."
        otp_match = re.search(r'(_OTP_[a-f0-9]+)', otp_body)
        if not otp_match:
            logging.error(f"OTP token not found in response. Body: {otp_body[:500]}")
            return False, "OTP token not found. Ensure admin rights."
        otp_token = otp_match.group(1)
        logging.info(f"OTP token: {otp_token}")

        login_endpoint = f"/accounts/login_otp/{otp_token}/?lang=en&noredirect&bastionadm=true"
        logging.info(f"Step 3: GET {login_endpoint}")
        status_login, _ = make_request("GET", login_endpoint)
        if status_login is None or not (200 <= status_login < 300):
            logging.error(f"OTP validation failed, status {status_login}")
            return False, f"OTP validation failed (HTTP {status_login})."

        logging.info("Step 4: GET /users?bastionadm=true")
        make_request("GET", "/users?bastionadm=true")

        logging.info("Step 5: GET /users/ajax_users/?sEcho=1&iDisplayStart=0&iDisplayLength=-1")
        status_ajax, ajax_body = make_request("GET", "/users/ajax_users/?sEcho=1&iDisplayStart=0&iDisplayLength=-1")
        if status_ajax is None or not (200 <= status_ajax < 300):
            logging.error(f"AJAX request failed, status {status_ajax}")
            return False, f"Fetching user list failed (HTTP {status_ajax})."

        pattern_lock = rf'data-url=["\']/users/unlock/([a-f0-9]+)/["\'][^>]*data-user=["\']{re.escape(target_user)}["\']'
        id_match = re.search(pattern_lock, ajax_body, re.IGNORECASE)
        if not id_match:
            pattern_checkbox = rf'value=["\']([a-f0-9]+)["\'][^>]*title=["\']{re.escape(target_user)}["\']'
            id_match = re.search(pattern_checkbox, ajax_body, re.IGNORECASE)
        if not id_match:
            logging.error(f"User ID for '{target_user}' not found in AJAX response.")
            logging.debug(f"AJAX body snippet: {ajax_body[:1000]}")
            make_request("POST", "/api/logout")
            return False, f"User ID not found for '{target_user}'."
        user_id = id_match.group(1)
        logging.info(f"Found user ID: {user_id}")

        logging.info(f"Step 6: GET /users/unlock/{user_id}/")
        status_unlock, _ = make_request("GET", f"/users/unlock/{user_id}/")
        if status_unlock is None or not (200 <= status_unlock < 400):
            logging.error(f"Unlock request failed, status {status_unlock}")

        logging.info("Step 7: POST /api/logout")
        make_request("POST", "/api/logout")

        logging.info(f"UNLOCK PROCESS for '{target_user}' completed successfully.")
        return True, "User unlocked successfully."

    except Exception as e:
        logging.exception(f"Unhandled exception during unlock: {e}")
        try:
            make_request("POST", "/api/logout")
        except:
            pass
        return False, f"Unlock failed: {str(e)}"


class LocalRequestHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        try:
            if self.path == '/':
                with open(HTML_FILE, 'r', encoding='utf-8') as f:
                    html_content = f.read()
                self.send_response(200)
                self.send_header('Content-type', 'text/html; charset=utf-8')
                self.end_headers()
                self.wfile.write(html_content.encode('utf-8'))
            else:
                super().do_GET()
        except (ConnectionAbortedError, ConnectionResetError):
            logging.warning("Client disconnected during GET response.")
        except Exception as e:
            logging.exception("Error in do_GET")
            try:
                self.send_response(500)
                self.end_headers()
                self.wfile.write(str(e).encode('utf-8'))
            except (ConnectionAbortedError, ConnectionResetError):
                pass

    def do_POST(self):
        try:
            if self.path == '/local-unlock':
                length = int(self.headers.get('Content-Length', 0))
                body = self.rfile.read(length)
                logging.debug(f"POST /local-unlock received body: {body[:200]}...")
                data = json.loads(body)
                host = data.get('host')
                admin_user = data.get('admin_user')
                admin_pass = data.get('admin_pass')
                target_user = data.get('target_user')

                if not all([host, admin_user, admin_pass, target_user]):
                    missing = [k for k, v in {"host": host, "admin_user": admin_user, "admin_pass": admin_pass, "target_user": target_user}.items() if not v]
                    logging.warning(f"Missing fields in /local-unlock: {missing}")
                    self.send_response(400)
                    self.end_headers()
                    self.wfile.write(b"Missing required fields.")
                    return

                logging.info(f"Calling unlock_bastion_user for target '{target_user}'")
                success, msg = unlock_bastion_user(host, admin_user, admin_pass, target_user)

                if success:
                    self.send_response(200)
                else:
                    self.send_response(500)
                self.send_header('Content-Type', 'text/plain; charset=utf-8')
                self.end_headers()
                self.wfile.write(msg.encode('utf-8'))
                logging.info(f"Unlock result: success={success}, msg={msg}")

            elif self.path == '/proxy':
                length = int(self.headers.get('Content-Length', 0))
                body = self.rfile.read(length)
                data = json.loads(body)
                host = data.get('host', '').rstrip('/')
                admin_user = data.get('admin_user', '')
                admin_pass = data.get('admin_pass', '')
                method = data.get('method', 'GET').upper()
                endpoint = data.get('endpoint', '')
                payload = data.get('payload', None)

                if not all([host, admin_user, admin_pass, endpoint]):
                    self.send_response(400)
                    self.end_headers()
                    self.wfile.write(b"Missing proxy fields.")
                    return

                if method == 'PUT' and re.match(r'^/api/users/[^/]+$', endpoint):
                    if payload is not None:
                        if not isinstance(payload, dict):
                            self.send_response(400)
                            self.end_headers()
                            self.wfile.write(b"Invalid payload format.")
                            return
                        allowed_fields = {'display_name', 'password'}
                        if 'password' in payload:
                            allowed_fields.add('force_change_pwd')
                        extra = set(payload.keys()) - allowed_fields
                        if extra:
                            logging.warning(f"Blocked update for {endpoint}: extra fields {extra}")
                            self.send_response(403)
                            self.end_headers()
                            self.wfile.write(b"Only display_name and password modifications are allowed.")
                            return

                url = f"{host}{endpoint}"
                req_body = json.dumps(payload).encode('utf-8') if payload is not None else None
                req = urllib.request.Request(url, data=req_body, method=method)
                
                auth_str = f"{admin_user}:{admin_pass}"
                b64_auth = base64.b64encode(auth_str.encode('utf-8')).decode('utf-8')
                req.add_header('Authorization', f'Basic {b64_auth}')
                req.add_header('Accept', 'application/json')
                
                if payload is not None:
                    req.add_header('Content-Type', 'application/json')

                ctx = ssl.create_default_context()
                ctx.check_hostname = False
                ctx.verify_mode = ssl.CERT_NONE
                
                try:
                    with urllib.request.urlopen(req, context=ctx, timeout=15) as response:
                        res_body = response.read()
                        status_code = response.getcode()
                        content_type = response.headers.get('Content-Type', 'application/json')
                except urllib.error.HTTPError as e:
                    res_body = e.read()
                    status_code = e.code
                    content_type = e.headers.get('Content-Type', 'application/json')

                if method == 'GET' and endpoint.startswith('/api/users') and 'limit=-1' in endpoint:
                    try:
                        users = json.loads(res_body)
                        if isinstance(users, list):
                            allowed_fields = {
                                "user_name", "display_name", "is_disabled",
                                "is_locked", "force_change_pwd", "last_connection","expiration_date"
                            }
                            filtered_users = [
                                {k: v for k, v in user.items() if k in allowed_fields}
                                for user in users
                            ]
                            res_body = json.dumps(filtered_users).encode('utf-8')
                            content_type = 'application/json'
                    except Exception as e:
                        logging.warning(f"Filtering failed, sending original response: {e}")

                self.send_response(status_code)
                self.send_header('Content-Type', content_type)
                self.end_headers()
                self.wfile.write(res_body)

            else:
                self.send_response(404)
                self.end_headers()

        except (ConnectionAbortedError, ConnectionResetError):
            logging.warning("Client disconnected during POST response.")
        except Exception as e:
            logging.exception(f"Error in do_POST handler: {e}")
            try:
                self.send_response(500)
                self.end_headers()
                self.wfile.write(str(e).encode('utf-8'))
            except (ConnectionAbortedError, ConnectionResetError):
                pass


if __name__ == '__main__':
    with socketserver.TCPServer(("", PORT), LocalRequestHandler) as httpd:
        print(f"Serving at port {PORT}")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass
