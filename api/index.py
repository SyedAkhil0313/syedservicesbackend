from http.server import BaseHTTPRequestHandler
import json
import urllib.parse
import sys
import os
import uuid

# Add parent directory to sys.path to import database
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import database

ADMIN_SESSIONS = {}

class handler(BaseHTTPRequestHandler):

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
        database.init_db()
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path
        query = urllib.parse.parse_qs(parsed_url.query)

        if '/api/orders/track' in path:
            q_str = query.get('q', [''])[0] or query.get('phone', [''])[0] or query.get('code', [''])[0]
            if not q_str:
                self._send_json({'error': 'Please provide order code or phone number'}, status=400)
                return
            orders = database.get_order_by_code_or_phone(q_str)
            self._send_json({'success': True, 'orders': orders})
            return

        elif '/api/admin/orders' in path:
            if not self._is_admin_authenticated():
                self._send_json({'error': 'Unauthorized'}, status=401)
                return
            status = query.get('status', ['All'])[0]
            appliance = query.get('appliance', ['All'])[0]
            search = query.get('search', [''])[0]
            orders = database.get_orders(status=status, appliance=appliance, search=search)
            self._send_json({'success': True, 'orders': orders})
            return

        elif '/api/admin/stats' in path:
            if not self._is_admin_authenticated():
                self._send_json({'error': 'Unauthorized'}, status=401)
                return
            stats = database.get_stats()
            self._send_json({'success': True, 'stats': stats})
            return

        self._send_json({'error': 'Endpoint not found'}, status=404)

    def do_POST(self):
        database.init_db()
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path

        content_length = int(self.headers.get('Content-Length', 0))
        body_bytes = self.rfile.read(content_length) if content_length > 0 else b'{}'
        
        try:
            body = json.loads(body_bytes.decode('utf-8'))
        except json.JSONDecodeError:
            self._send_json({'error': 'Invalid JSON format'}, status=400)
            return

        if '/api/orders' in path:
            required_fields = ['customer_name', 'phone', 'address', 'appliance_type', 'service_type']
            missing = [f for f in required_fields if not body.get(f)]
            if missing:
                self._send_json({'error': f'Missing required fields: {", ".join(missing)}'}, status=400)
                return

            new_order = database.create_order(body)
            self._send_json({'success': True, 'order': new_order}, status=201)
            return

        elif '/api/admin/login' in path:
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

        elif '/api/admin/logout' in path:
            token = self._get_auth_token()
            if token in ADMIN_SESSIONS:
                del ADMIN_SESSIONS[token]
            self._send_json({'success': True, 'message': 'Logged out'})
            return

        self._send_json({'error': 'Endpoint not found'}, status=404)

    def do_PATCH(self):
        database.init_db()
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path

        if '/api/admin/orders/' in path:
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
        database.init_db()
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path

        if '/api/admin/orders/' in path:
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
