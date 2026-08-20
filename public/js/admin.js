/* -------------------------------------------------------------
   ADMIN DASHBOARD JS - AKHIL SERVICES
   ------------------------------------------------------------- */

let authToken = localStorage.getItem('akhil_admin_token') || null;
let currentAdminUsername = localStorage.getItem('akhil_admin_user') || 'admin';
let cachedOrders = [];
let searchTimeout = null;

document.addEventListener('DOMContentLoaded', () => {
  if (authToken) {
    showDashboardView();
  } else {
    showLoginOverlay();
  }

  const loginForm = document.getElementById('adminLoginForm');
  if (loginForm) {
    loginForm.addEventListener('submit', handleAdminLogin);
  }

  const editForm = document.getElementById('editOrderForm');
  if (editForm) {
    editForm.addEventListener('submit', handleSaveEdit);
  }
});

function showLoginOverlay() {
  document.getElementById('loginOverlay').classList.add('active');
  document.getElementById('adminMain').style.display = 'none';
}

function showDashboardView() {
  document.getElementById('loginOverlay').classList.remove('active');
  document.getElementById('adminMain').style.display = 'block';
  document.getElementById('currentAdminName').textContent = currentAdminUsername;
  refreshDashboard();
}

async function handleAdminLogin(e) {
  e.preventDefault();
  const user = document.getElementById('adminUser').value.trim();
  const pass = document.getElementById('adminPass').value.trim();
  const errorDiv = document.getElementById('loginError');

  errorDiv.style.display = 'none';

  try {
    const res = await fetch('/api/admin/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username: user, password: pass })
    });

    const data = await res.json();

    if (data.success && data.token) {
      authToken = data.token;
      currentAdminUsername = data.username;
      localStorage.setItem('akhil_admin_token', authToken);
      localStorage.setItem('akhil_admin_user', currentAdminUsername);
      showDashboardView();
    } else {
      errorDiv.textContent = data.error || 'Invalid login details';
      errorDiv.style.display = 'block';
    }
  } catch (err) {
    console.error(err);
    errorDiv.textContent = 'Server connection error';
    errorDiv.style.display = 'block';
  }
}

function adminLogout() {
  if (authToken) {
    fetch('/api/admin/logout', {
      method: 'POST',
      headers: { 'Authorization': `Bearer ${authToken}` }
    }).catch(() => {});
  }
  authToken = null;
  localStorage.removeItem('akhil_admin_token');
  localStorage.removeItem('akhil_admin_user');
  showLoginOverlay();
}

function refreshDashboard() {
  loadStats();
  loadOrders();
}

async function loadStats() {
  if (!authToken) return;
  try {
    const res = await fetch('/api/admin/stats', {
      headers: { 'Authorization': `Bearer ${authToken}` }
    });
    const data = await res.json();
    if (data.success && data.stats) {
      const s = data.stats;
      document.getElementById('statTotal').textContent = s.total_orders;
      document.getElementById('statPending').textContent = s.pending_orders;
      document.getElementById('statInProgress').textContent = s.in_progress_orders;
      document.getElementById('statCompleted').textContent = s.completed_orders;
      document.getElementById('statRevenue').textContent = `₹${s.total_revenue.toLocaleString('en-IN')}`;
    }
  } catch (err) {
    console.error('Error fetching stats:', err);
  }
}

function debounceSearch() {
  clearTimeout(searchTimeout);
  searchTimeout = setTimeout(loadOrders, 300);
}

async function loadOrders() {
  if (!authToken) return;

  const tbody = document.getElementById('ordersTableBody');
  const status = document.getElementById('filterStatus').value;
  const appliance = document.getElementById('filterAppliance').value;
  const search = document.getElementById('adminSearch').value.trim();

  try {
    const url = `/api/admin/orders?status=${encodeURIComponent(status)}&appliance=${encodeURIComponent(appliance)}&search=${encodeURIComponent(search)}`;
    const res = await fetch(url, {
      headers: { 'Authorization': `Bearer ${authToken}` }
    });

    if (res.status === 401) {
      adminLogout();
      return;
    }

    const data = await res.json();

    if (data.success && data.orders) {
      cachedOrders = data.orders;
      renderOrdersTable(data.orders);
    }
  } catch (err) {
    console.error(err);
    tbody.innerHTML = '<tr><td colspan="7" style="text-align: center; color: #f87171;">Failed to load orders.</td></tr>';
  }
}

function renderOrdersTable(orders) {
  const tbody = document.getElementById('ordersTableBody');

  if (orders.length === 0) {
    tbody.innerHTML = `
      <tr>
        <td colspan="7" style="text-align: center; color: #94a3b8; padding: 2.5rem;">
          No matching service orders found.
        </td>
      </tr>
    `;
    return;
  }

  tbody.innerHTML = orders.map(o => {
    const statusClass = `status-${o.status.toLowerCase().replace(/\s+/g, '-')}`;
    const formattedPhone = o.phone.replace(/[^0-9]/g, '');
    const cleanPhone = formattedPhone.startsWith('91') ? formattedPhone : `91${formattedPhone}`;

    return `
      <tr>
        <td>
          <strong style="color: var(--accent-cyan); font-family: 'Space Grotesk', sans-serif;">${o.order_code}</strong>
          <div style="font-size: 0.75rem; color: #64748b;">${formatDate(o.created_at)}</div>
        </td>
        <td>
          <strong style="color: #fff;">${escapeHtml(o.customer_name)}</strong>
          <div style="font-size: 0.85rem; display: flex; gap: 0.5rem; margin-top: 0.2rem;">
            <a href="tel:${escapeHtml(o.phone)}" style="color: #38bdf8;">📞 ${escapeHtml(o.phone)}</a>
            <a href="https://wa.me/${cleanPhone}" target="_blank" style="color: #4ade80;">💬 WA</a>
          </div>
          ${o.email ? `<div style="font-size: 0.75rem; color: #94a3b8;">${escapeHtml(o.email)}</div>` : ''}
        </td>
        <td>
          <span style="font-weight: 600; color: #e2e8f0;">${o.appliance_type}</span>
          <div style="font-size: 0.8rem; color: #94a3b8;">${o.service_type}</div>
        </td>
        <td>
          <div style="max-width: 220px; font-size: 0.85rem; color: #cbd5e1; word-wrap: break-word;">${escapeHtml(o.address)}</div>
          <div style="font-size: 0.75rem; color: #94a3b8; margin-top: 0.2rem;">
            📅 ${o.preferred_date || 'ASAP'} | ${o.preferred_time || ''}
          </div>
        </td>
        <td>
          <select onchange="quickStatusChange(${o.id}, this.value)" class="form-select status-badge ${statusClass}" style="border: none; cursor: pointer; padding: 0.35rem 0.6rem;">
            <option value="Pending" ${o.status === 'Pending' ? 'selected' : ''}>🟡 Pending</option>
            <option value="Confirmed" ${o.status === 'Confirmed' ? 'selected' : ''}>🔵 Confirmed</option>
            <option value="In Progress" ${o.status === 'In Progress' ? 'selected' : ''}>🟣 In Progress</option>
            <option value="Completed" ${o.status === 'Completed' ? 'selected' : ''}>🟢 Completed</option>
            <option value="Cancelled" ${o.status === 'Cancelled' ? 'selected' : ''}>🔴 Cancelled</option>
          </select>
        </td>
        <td>
          <div style="font-size: 0.85rem; color: #e2e8f0;">
            ${o.estimated_cost ? `<strong style="color: #4ade80;">₹${o.estimated_cost}</strong><br>` : ''}
            <span style="color: #94a3b8;">${escapeHtml(o.admin_notes || o.notes || 'No notes')}</span>
          </div>
        </td>
        <td>
          <div class="flex gap-1">
            <button onclick="openEditModal(${o.id})" class="btn btn-outline" style="padding: 0.4rem 0.6rem; font-size: 0.8rem; color: #38bdf8; border-color: #0284c7;">
              ✏️ Edit
            </button>
            <button onclick="deleteOrder(${o.id}, '${o.order_code}')" class="btn btn-outline" style="padding: 0.4rem 0.6rem; font-size: 0.8rem; color: #f87171; border-color: #991b1b;">
              🗑️
            </button>
          </div>
        </td>
      </tr>
    `;
  }).join('');
}

async function quickStatusChange(orderId, newStatus) {
  if (!authToken) return;
  const order = cachedOrders.find(o => o.id === orderId);

  try {
    const res = await fetch(`/api/admin/orders/${orderId}`, {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${authToken}`
      },
      body: JSON.stringify({
        status: newStatus,
        admin_notes: order ? order.admin_notes : '',
        estimated_cost: order ? order.estimated_cost : 0.0
      })
    });
    const data = await res.json();
    if (data.success) {
      refreshDashboard();
    } else {
      alert('Failed to update status: ' + data.error);
    }
  } catch (err) {
    console.error(err);
    alert('Server error updating status');
  }
}

function openEditModal(orderId) {
  const order = cachedOrders.find(o => o.id === orderId);
  if (!order) return;

  document.getElementById('editOrderId').value = order.id;
  document.getElementById('editOrderCodeDisplay').textContent = order.order_code;
  document.getElementById('editStatus').value = order.status;
  document.getElementById('editCost').value = order.estimated_cost || '';
  document.getElementById('editAdminNotes').value = order.admin_notes || '';

  document.getElementById('editModal').classList.add('active');
}

function closeEditModal() {
  document.getElementById('editModal').classList.remove('active');
}

async function handleSaveEdit(e) {
  e.preventDefault();
  if (!authToken) return;

  const orderId = document.getElementById('editOrderId').value;
  const status = document.getElementById('editStatus').value;
  const cost = document.getElementById('editCost').value;
  const notes = document.getElementById('editAdminNotes').value;

  try {
    const res = await fetch(`/api/admin/orders/${orderId}`, {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${authToken}`
      },
      body: JSON.stringify({
        status: status,
        estimated_cost: cost,
        admin_notes: notes
      })
    });

    const data = await res.json();
    if (data.success) {
      closeEditModal();
      refreshDashboard();
    } else {
      alert('Error updating order: ' + data.error);
    }
  } catch (err) {
    console.error(err);
    alert('Server error');
  }
}

async function deleteOrder(orderId, orderCode) {
  if (!confirm(`Are you sure you want to delete order ${orderCode}?`)) return;
  if (!authToken) return;

  try {
    const res = await fetch(`/api/admin/orders/${orderId}`, {
      method: 'DELETE',
      headers: { 'Authorization': `Bearer ${authToken}` }
    });
    const data = await res.json();
    if (data.success) {
      refreshDashboard();
    } else {
      alert('Could not delete order: ' + data.error);
    }
  } catch (err) {
    console.error(err);
    alert('Server error');
  }
}

function exportToCSV() {
  if (cachedOrders.length === 0) {
    alert('No orders to export');
    return;
  }

  const headers = ["Order Code", "Customer Name", "Phone", "Email", "Appliance", "Service", "Address", "Date", "Status", "Cost (INR)", "Admin Notes"];
  const rows = cachedOrders.map(o => [
    `"${o.order_code}"`,
    `"${o.customer_name}"`,
    `"${o.phone}"`,
    `"${o.email || ''}"`,
    `"${o.appliance_type}"`,
    `"${o.service_type}"`,
    `"${o.address.replace(/"/g, '""')}"`,
    `"${o.preferred_date || ''}"`,
    `"${o.status}"`,
    `"${o.estimated_cost || 0}"`,
    `"${(o.admin_notes || '').replace(/"/g, '""')}"`
  ]);

  const csvContent = "data:text/csv;charset=utf-8," + [headers.join(","), ...rows.map(r => r.join(","))].join("\n");
  const encodedUri = encodeURI(csvContent);
  const link = document.createElement("a");
  link.setAttribute("href", encodedUri);
  link.setAttribute("download", `akhil_service_orders_${new Date().toISOString().split('T')[0]}.csv`);
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
}

function formatDate(dateStr) {
  if (!dateStr) return '';
  const d = new Date(dateStr);
  return d.toLocaleDateString('en-IN', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' });
}

function escapeHtml(str) {
  if (!str) return '';
  return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}
