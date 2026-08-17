<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Admin Dashboard | Akhil Services</title>
<link rel="stylesheet" href="style.css">
</head>
<body class="admin-body">

  <!-- LOGIN SCREEN -->
  <div id="loginScreen" style="min-height:100vh; display:flex; align-items:center; justify-content:center; padding: 1.5rem;">
    <div class="modal-card" style="max-width: 400px; width: 100%; background:#1e293b; border: 1px solid #334155;">
      <div class="brand-logo" style="color:#f8fafc; margin-bottom: 1.5rem; justify-content:center;">
        <span class="brand-icon-box">💧</span>
        Akhil Services Admin
      </div>

      <form id="loginForm">
        <div class="form-group" style="margin-bottom: 1rem;">
          <label class="form-label" style="color:#e2e8f0;" for="loginEmail">Email</label>
          <input class="form-input" type="email" id="loginEmail" style="background:#0f172a; border-color:#334155; color:#f8fafc;" required>
        </div>
        <div class="form-group" style="margin-bottom: 1.25rem;">
          <label class="form-label" style="color:#e2e8f0;" for="loginPassword">Password</label>
          <input class="form-input" type="password" id="loginPassword" style="background:#0f172a; border-color:#334155; color:#f8fafc;" required>
        </div>
        <button type="submit" class="btn btn-primary" style="width:100%;" id="loginBtn">Sign In</button>
        <p id="loginError" style="color:#f87171; font-size:0.875rem; margin-top:0.75rem; text-align:center;"></p>
      </form>
    </div>
  </div>

  <!-- DASHBOARD (hidden until signed in) -->
  <div id="dashboardScreen" class="hidden">
    <header class="admin-header">
      <div class="container flex justify-between items-center">
        <a href="index.html" class="brand-logo" style="color:#f8fafc;">
          <span class="brand-icon-box">💧</span>
          Akhil Services — Admin
        </a>
        <div class="flex items-center gap-2">
          <span style="color:#94a3b8; font-size:0.9rem;">Signed in as <strong id="adminEmailLabel" style="color:#f8fafc;"></strong></span>
          <a href="index.html" class="btn btn-outline" style="border-color:#334155; color:#e2e8f0;">← Back to Site</a>
          <button class="btn btn-outline" id="logoutBtn" style="border-color:#334155; color:#e2e8f0;">Log Out</button>
        </div>
      </div>
    </header>

    <main class="container" style="padding: 2.5rem 1.5rem 4rem;">

      <div class="admin-stats-grid">
        <div class="admin-stat-card accent-blue">
          <span class="stat-icon">📋</span>
          <h4>Total Orders</h4>
          <div class="val" id="statTotal">–</div>
        </div>
        <div class="admin-stat-card accent-amber">
          <span class="stat-icon">⏳</span>
          <h4>Pending</h4>
          <div class="val" id="statPending">–</div>
        </div>
        <div class="admin-stat-card accent-violet">
          <span class="stat-icon">🔧</span>
          <h4>In Progress</h4>
          <div class="val" id="statProgress">–</div>
        </div>
        <div class="admin-stat-card accent-green">
          <span class="stat-icon">✅</span>
          <h4>Completed</h4>
          <div class="val" id="statCompleted">–</div>
        </div>
      </div>

      <div class="flex justify-between items-center" style="margin-bottom: 1.25rem;">
        <h2 style="font-family:'Space Grotesk', sans-serif; font-size:1.4rem;">Service Requests</h2>
        <input class="form-input" type="text" id="searchBox" placeholder="Search by order ID or customer..." style="max-width: 280px; background:#0f172a; border-color:#334155; color:#f8fafc;">
      </div>

      <p id="adminMessage" style="color:#94a3b8; margin-bottom:1rem;"></p>

      <div class="admin-table-wrapper">
        <table class="admin-table">
          <thead>
            <tr>
              <th>Order ID</th>
              <th>Customer</th>
              <th>Service</th>
              <th>Date</th>
              <th>Status</th>
              <th>Update</th>
            </tr>
          </thead>
          <tbody id="ordersBody">
            <tr><td colspan="6" style="text-align:center; color:#64748b;">Loading orders…</td></tr>
          </tbody>
        </table>
      </div>
    </main>
  </div>

  <!-- Firebase (database + login) -->
  <script src="https://www.gstatic.com/firebasejs/10.13.0/firebase-app-compat.js"></script>
  <script src="https://www.gstatic.com/firebasejs/10.13.0/firebase-firestore-compat.js"></script>
  <script src="https://www.gstatic.com/firebasejs/10.13.0/firebase-auth-compat.js"></script>
  <script src="firebase-config.js"></script>

  <script>
    const loginScreen = document.getElementById('loginScreen');
    const dashboardScreen = document.getElementById('dashboardScreen');
    const loginForm = document.getElementById('loginForm');
    const loginError = document.getElementById('loginError');
    const loginBtn = document.getElementById('loginBtn');
    const adminEmailLabel = document.getElementById('adminEmailLabel');
    const logoutBtn = document.getElementById('logoutBtn');

    if (typeof auth === 'undefined') {
      loginError.textContent = 'Backend not configured yet — open firebase-config.js and paste in your Firebase keys.';
    } else {
      // Keep login screen / dashboard in sync with sign-in state
      auth.onAuthStateChanged(user => {
        if (user) {
          loginScreen.classList.add('hidden');
          dashboardScreen.classList.remove('hidden');
          adminEmailLabel.textContent = user.email;
          startOrdersListener();
        } else {
          loginScreen.classList.remove('hidden');
          dashboardScreen.classList.add('hidden');
        }
      });

      loginForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        loginError.textContent = '';
        loginBtn.disabled = true;
        loginBtn.textContent = 'Signing in...';

        const email = document.getElementById('loginEmail').value;
        const password = document.getElementById('loginPassword').value;

        try {
          await auth.signInWithEmailAndPassword(email, password);
        } catch (err) {
          loginError.textContent = 'Incorrect email or password. If this is your first time, create the admin user in Firebase Console > Authentication > Users.';
        } finally {
          loginBtn.disabled = false;
          loginBtn.textContent = 'Sign In';
        }
      });

      logoutBtn.addEventListener('click', () => auth.signOut());
    }

    // ---------------- Orders table (only runs after login) ----------------
    const ordersBody = document.getElementById('ordersBody');
    const adminMessage = document.getElementById('adminMessage');
    const searchBox = document.getElementById('searchBox');

    const STATUS_LABEL = {
      pending: 'Pending',
      confirmed: 'Confirmed',
      'in-progress': 'In Progress',
      completed: 'Completed',
      cancelled: 'Cancelled'
    };

    let allOrders = [];
    let listenerStarted = false;

    function renderOrders(orders) {
      if (orders.length === 0) {
        ordersBody.innerHTML = `<tr><td colspan="6" style="text-align:center; color:#64748b;">No orders found.</td></tr>`;
        return;
      }

      ordersBody.innerHTML = orders.map(o => `
        <tr>
          <td>#${o.orderId}</td>
          <td>${o.fullName || '-'}</td>
          <td>${o.serviceType || '-'}</td>
          <td>${o.prefDate || '-'}</td>
          <td><span class="status-badge status-${o.status}">${STATUS_LABEL[o.status] || o.status}</span></td>
          <td>
            <select class="form-select status-select" data-id="${o.orderId}" style="background:#0f172a; border-color:#334155; color:#f8fafc; padding:0.4rem 0.6rem; font-size:0.85rem;">
              ${Object.keys(STATUS_LABEL).map(s => `<option value="${s}" ${s === o.status ? 'selected' : ''}>${STATUS_LABEL[s]}</option>`).join('')}
            </select>
          </td>
        </tr>
      `).join('');

      document.querySelectorAll('.status-select').forEach(sel => {
        sel.addEventListener('change', async (e) => {
          const id = e.target.dataset.id;
          const newStatus = e.target.value;
          try {
            await db.collection('bookings').doc(id).update({ status: newStatus });
          } catch (err) {
            console.error(err);
            alert('Could not update status. Please try again.');
          }
        });
      });
    }

    function updateStats(orders) {
      document.getElementById('statTotal').textContent = orders.length;
      document.getElementById('statPending').textContent = orders.filter(o => o.status === 'pending').length;
      document.getElementById('statProgress').textContent = orders.filter(o => o.status === 'in-progress').length;
      document.getElementById('statCompleted').textContent = orders.filter(o => o.status === 'completed').length;
    }

    function applySearch() {
      const term = searchBox.value.trim().toLowerCase();
      if (!term) {
        renderOrders(allOrders);
        return;
      }
      const filtered = allOrders.filter(o =>
        (o.orderId || '').toLowerCase().includes(term) ||
        (o.fullName || '').toLowerCase().includes(term)
      );
      renderOrders(filtered);
    }

    searchBox.addEventListener('input', applySearch);

    function startOrdersListener() {
      if (listenerStarted) return; // avoid attaching multiple listeners on repeated logins
      listenerStarted = true;

      db.collection('bookings').orderBy('createdAt', 'desc').onSnapshot(
        (snapshot) => {
          allOrders = snapshot.docs.map(doc => doc.data());
          updateStats(allOrders);
          applySearch();
        },
        (err) => {
          console.error(err);
          adminMessage.textContent = 'Could not load orders. Check your Firestore security rules and connection.';
          adminMessage.style.color = '#f87171';
        }
      );
    }
  </script>

</body>
</html>
