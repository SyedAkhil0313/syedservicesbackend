import os
import json
import uuid
import urllib.parse
from http.server import HTTPServer, SimpleHTTPRequestHandler
import database

PORT = 8000
PUBLIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "public")

# Optional Google Sheets Webhook URL (set your Apps Script URL here)
GOOGLE_SHEET_WEBHOOK_URL = ""

# Active admin sessions dictionary { token: username }
ADMIN_SESSIONS = {}

def send_to_google_sheets(order_data):
    if not GOOGLE_SHEET_WEBHOOK_URL:
        return
    try:
        import threading
        def _post():
            try:
                payload = json.dumps(order_data).encode('utf-8')
                req = urllib.request.Request(
                    GOOGLE_SHEET_WEBHOOK_URL,
                    data=payload,
                    headers={'Content-Type': 'application/json'}
                )
                urllib.request.urlopen(req, timeout=5)
                print(f"📊 Order {order_data.get('order_code')} synced to Google Sheets!")
            except Exception as err:
                print(f"⚠️ Google Sheets sync notice: {err}")

        # Post in background thread so customer response is instant
        threading.Thread(target=_post, daemon=True).start()
    except Exception as e:
        print(f"Error starting Google Sheets sync thread: {e}")


class CustomHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=PUBLIC_DIR, **kwargs)

    def _send_json(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PATCH, DELETE, OPTIONS')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))

    def _get_auth_token(self):
        auth_header = self.headers.get('Authorization', '')
        if auth_header.startswith('Bearer '):
            return auth_header.split('Bearer ')[1]
        return None

    def _is_admin_authenticated(self):
        token = self._get_auth_token()
        return token in ADMIN_SESSIONS if token else False

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PATCH, DELETE, OPTIONS')
        self.end_headers()

    def do_GET(self):
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path
        query = urllib.parse.parse_qs(parsed_url.query)

        # API Endpoints
        if path == '/api/orders/track':
            q_str = query.get('q', [''])[0] or query.get('phone', [''])[0] or query.get('code', [''])[0]
            if not q_str:
                self._send_json({'error': 'Please provide order code or phone number'}, status=400)
                return
            orders = database.get_order_by_code_or_phone(q_str)
            self._send_json({'success': True, 'orders': orders})
            return

        elif path == '/api/admin/orders':
            if not self._is_admin_authenticated():
                self._send_json({'error': 'Unauthorized'}, status=401)
                return
            status = query.get('status', ['All'])[0]
            appliance = query.get('appliance', ['All'])[0]
            search = query.get('search', [''])[0]
            orders = database.get_orders(status=status, appliance=appliance, search=search)
            self._send_json({'success': True, 'orders': orders})
            return

        elif path == '/api/admin/stats':
            if not self._is_admin_authenticated():
                self._send_json({'error': 'Unauthorized'}, status=401)
                return
            stats = database.get_stats()
            self._send_json({'success': True, 'stats': stats})
            return

        # Serve SPA / index.html default for /
        if path == '/':
            self.path = '/index.html'

        return super().do_GET()

    def do_POST(self):
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path

        content_length = int(self.headers.get('Content-Length', 0))
        body_bytes = self.rfile.read(content_length) if content_length > 0 else b'{}'
        
        try:
            body = json.loads(body_bytes.decode('utf-8'))
        except json.JSONDecodeError:
            self._send_json({'error': 'Invalid JSON format'}, status=400)
            return

        if path == '/api/orders':
            required_fields = ['customer_name', 'phone', 'address', 'appliance_type', 'service_type']
            missing = [f for f in required_fields if not body.get(f)]
            if missing:
                self._send_json({'error': f'Missing required fields: {", ".join(missing)}'}, status=400)
                return

            new_order = database.create_order(body)
            send_to_google_sheets(new_order)
            self._send_json({'success': True, 'order': new_order}, status=201)
            return

        elif path == '/api/admin/login':
            username = body.get('username', '').strip()
            password = body.get('password', '').strip()
            admin = database.verify_admin(username, password)
            if admin:
                token = str(uuid.uuid4())
                ADMIN_SESSIONS[token] = username
                self._send_json({
                    'success': True, 
                    'token': token, 
                    'username': username,
                    'message': 'Login successful'
                })
            else:
                self._send_json({'error': 'Invalid username or password'}, status=401)
            return

        elif path == '/api/admin/logout':
            token = self._get_auth_token()
            if token in ADMIN_SESSIONS:
                del ADMIN_SESSIONS[token]
            self._send_json({'success': True, 'message': 'Logged out'})
            return

        else:
            self._send_json({'error': 'Endpoint not found'}, status=404)

    def do_PATCH(self):
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path

        if path.startswith('/api/admin/orders/'):
            if not self._is_admin_authenticated():
                self._send_json({'error': 'Unauthorized'}, status=401)
                return

            try:
                order_id = int(path.split('/')[-1])
            except ValueError:
                self._send_json({'error': 'Invalid order ID'}, status=400)
                return

            content_length = int(self.headers.get('Content-Length', 0))
            body_bytes = self.rfile.read(content_length) if content_length > 0 else b'{}'
            
            try:
                body = json.loads(body_bytes.decode('utf-8'))
            except json.JSONDecodeError:
                self._send_json({'error': 'Invalid JSON format'}, status=400)
                return

            status = body.get('status', 'Pending')
            admin_notes = body.get('admin_notes', '')
            try:
                estimated_cost = float(body.get('estimated_cost', 0.0))
            except ValueError:
                estimated_cost = 0.0

            updated_order = database.update_order_status(order_id, status, admin_notes, estimated_cost)
            if updated_order:
                self._send_json({'success': True, 'order': updated_order})
            else:
                self._send_json({'error': 'Order not found'}, status=404)
            return

        self._send_json({'error': 'Endpoint not found'}, status=404)

    def do_DELETE(self):
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path

        if path.startswith('/api/admin/orders/'):
            if not self._is_admin_authenticated():
                self._send_json({'error': 'Unauthorized'}, status=401)
                return

            try:
                order_id = int(path.split('/')[-1])
            except ValueError:
                self._send_json({'error': 'Invalid order ID'}, status=400)
                return

            success = database.delete_order(order_id)
            if success:
                self._send_json({'success': True, 'message': 'Order deleted successfully'})
            else:
                self._send_json({'error': 'Order not found'}, status=404)
            return

        self._send_json({'error': 'Endpoint not found'}, status=404)

def run():
    database.init_db()
    server_address = ('', PORT)
    httpd = HTTPServer(server_address, CustomHandler)
    print(f"🚀 Akhil Water Purifier & AC Service Server running on http://localhost:{PORT}")
    print(f"📊 Admin Dashboard available at http://localhost:{PORT}/admin.html")
    httpd.serve_forever()

if __name__ == '__main__':
    run()
