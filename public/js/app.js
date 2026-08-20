/* -------------------------------------------------------------
   CUSTOMER PORTAL JS - AKHIL SERVICES
   ------------------------------------------------------------- */

let selectedAppliance = 'Water Purifier';

document.addEventListener('DOMContentLoaded', () => {
  // Set default preferred date to today
  const dateInput = document.getElementById('preferredDate');
  if (dateInput) {
    const today = new Date().toISOString().split('T')[0];
    dateInput.value = today;
    dateInput.min = today;
  }

  // Handle Form Submission
  const bookingForm = document.getElementById('bookingForm');
  if (bookingForm) {
    bookingForm.addEventListener('submit', handleBookingSubmit);
  }
});

function selectAppliance(type) {
  selectedAppliance = type;
  const optWater = document.getElementById('optWater');
  const optAC = document.getElementById('optAC');

  if (type === 'Water Purifier') {
    optWater.classList.add('selected');
    optAC.classList.remove('selected');
  } else {
    optAC.classList.add('selected');
    optWater.classList.remove('selected');
  }
}

function filterServices(category) {
  const cards = document.querySelectorAll('.service-card');
  const tabs = document.querySelectorAll('.tab-btn');

  tabs.forEach(tab => tab.classList.remove('active'));
  event.target.classList.add('active');

  cards.forEach(card => {
    if (category === 'all' || card.dataset.category === category) {
      card.style.display = 'flex';
    } else {
      card.style.display = 'none';
    }
  });
}

function scrollToBookingWithPreset() {
  const quickAppliance = document.getElementById('quickAppliance').value;
  const quickService = document.getElementById('quickService').value;

  selectAppliance(quickAppliance === 'Both' ? 'Water Purifier' : quickAppliance);
  document.getElementById('serviceType').value = quickService;

  const bookingElem = document.getElementById('booking');
  if (bookingElem) {
    bookingElem.scrollIntoView({ behavior: 'smooth' });
  }
}

async function handleBookingSubmit(e) {
  e.preventDefault();

  const submitBtn = e.target.querySelector('button[type="submit"]');
  const originalBtnText = submitBtn.innerHTML;
  submitBtn.disabled = true;
  submitBtn.innerHTML = '⌛ Submitting Request...';

  const orderData = {
    customer_name: document.getElementById('customerName').value,
    phone: document.getElementById('customerPhone').value,
    email: document.getElementById('customerEmail').value,
    appliance_type: selectedAppliance,
    service_type: document.getElementById('serviceType').value,
    address: document.getElementById('customerAddress').value,
    preferred_date: document.getElementById('preferredDate').value,
    preferred_time: document.getElementById('preferredTime').value,
    notes: document.getElementById('customerNotes').value
  };

  try {
    const res = await fetch('/api/orders', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(orderData)
    });

    const data = await res.json();

    if (data.success && data.order) {
      showBookingSuccessModal(data.order);
      document.getElementById('bookingForm').reset();
    } else {
      alert('Error: ' + (data.error || 'Could not place order. Please try again.'));
    }
  } catch (err) {
    console.error(err);
    alert('Server error. Please call us directly at 7676341191.');
  } finally {
    submitBtn.disabled = false;
    submitBtn.innerHTML = originalBtnText;
  }
}

function showBookingSuccessModal(order) {
  const modal = document.getElementById('bookingModal');
  const codeElem = document.getElementById('modalOrderCode');
  const waBtn = document.getElementById('modalWhatsAppBtn');

  codeElem.textContent = order.order_code;

  const msg = encodeURIComponent(
    `Hello Syed Akhil, I have placed a service booking!\n` +
    `Order Code: ${order.order_code}\n` +
    `Name: ${order.customer_name}\n` +
    `Appliance: ${order.appliance_type} (${order.service_type})\n` +
    `Phone: ${order.phone}`
  );

  waBtn.href = `https://wa.me/917676341191?text=${msg}`;
  modal.classList.add('active');
}

function closeModal() {
  const modal = document.getElementById('bookingModal');
  modal.classList.remove('active');
}

async function trackOrder() {
  const query = document.getElementById('trackQuery').value.trim();
  const resultBox = document.getElementById('trackingResult');

  if (!query) {
    alert('Please enter an Order Code or Mobile Number');
    return;
  }

  resultBox.style.display = 'block';
  resultBox.innerHTML = '<div style="text-align: center; color: var(--text-muted);">⌛ Searching database...</div>';

  try {
    const res = await fetch(`/api/orders/track?q=${encodeURIComponent(query)}`);
    const data = await res.json();

    if (data.success && data.orders && data.orders.length > 0) {
      renderTrackingResults(data.orders);
    } else {
      resultBox.innerHTML = `
        <div style="text-align: center; color: #ef4444; padding: 1rem;">
          ❌ No active service order found matching "<strong>${escapeHtml(query)}</strong>". Please check your Order Code or call <strong>7676341191</strong>.
        </div>
      `;
    }
  } catch (err) {
    console.error(err);
    resultBox.innerHTML = '<div style="text-align: center; color: #ef4444;">Error connecting to tracking service.</div>';
  }
}

function renderTrackingResults(orders) {
  const resultBox = document.getElementById('trackingResult');
  
  let html = orders.map(order => {
    const statusClass = `status-${order.status.toLowerCase().replace(/\s+/g, '-')}`;
    
    let step1 = 'active', step2 = '', step3 = '', step4 = '';
    if (order.status === 'Confirmed') { step2 = 'active'; }
    if (order.status === 'In Progress') { step2 = 'active'; step3 = 'active'; }
    if (order.status === 'Completed') { step2 = 'active'; step3 = 'active'; step4 = 'active'; }

    return `
      <div style="background: var(--bg-alt); padding: 1.5rem; border-radius: var(--radius-md); margin-bottom: 1.25rem; border: 1px solid var(--border-light);">
        <div class="flex justify-between items-center" style="margin-bottom: 1rem; flex-wrap: wrap; gap: 0.5rem;">
          <div>
            <strong style="font-size: 1.2rem; color: var(--primary-blue); font-family: 'Space Grotesk', sans-serif;">${order.order_code}</strong>
            <span style="font-size: 0.85rem; color: var(--text-muted); margin-left: 0.5rem;">(${order.appliance_type} - ${order.service_type})</span>
          </div>
          <span class="status-badge ${statusClass}">${order.status}</span>
        </div>

        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 0.75rem; font-size: 0.9rem; color: var(--text-main); margin-bottom: 1.25rem;">
          <div>👤 <strong>Customer:</strong> ${escapeHtml(order.customer_name)}</div>
          <div>📞 <strong>Phone:</strong> ${escapeHtml(order.phone)}</div>
          <div>📅 <strong>Preferred Date:</strong> ${order.preferred_date || 'Asap'} (${order.preferred_time || ''})</div>
          <div>📍 <strong>Address:</strong> ${escapeHtml(order.address)}</div>
        </div>

        ${order.admin_notes ? `
          <div style="background: rgba(2, 132, 199, 0.08); padding: 0.75rem 1rem; border-radius: var(--radius-sm); border-left: 3px solid var(--primary-blue); font-size: 0.875rem; margin-bottom: 1.25rem;">
            <strong>Technician Note:</strong> ${escapeHtml(order.admin_notes)}
          </div>
        ` : ''}

        <!-- Status Timeline -->
        <div class="timeline">
          <div class="timeline-step ${step1}">
            <div class="step-icon">1</div>
            <p style="font-size: 0.8rem;">Received</p>
          </div>
          <div class="timeline-step ${step2}">
            <div class="step-icon">2</div>
            <p style="font-size: 0.8rem;">Confirmed</p>
          </div>
          <div class="timeline-step ${step3}">
            <div class="step-icon">3</div>
            <p style="font-size: 0.8rem;">In Progress</p>
          </div>
          <div class="timeline-step ${step4}">
            <div class="step-icon">4</div>
            <p style="font-size: 0.8rem;">Completed</p>
          </div>
        </div>
      </div>
    `;
  }).join('');

  resultBox.innerHTML = html;
}

function escapeHtml(str) {
  if (!str) return '';
  return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}
