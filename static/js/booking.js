/**
 * MediSync - Appointment Booking Wizard Script
 * Handles real-time slot fetching, double-booking prevention, and form validation
 */

document.addEventListener('DOMContentLoaded', () => {
  const dateInput = document.getElementById('appointmentDate');
  const slotsContainer = document.getElementById('slotsContainer');
  const timeInput = document.getElementById('selectedTime');
  const bookSubmitBtn = document.getElementById('bookSubmitBtn');
  const doctorIdInput = document.getElementById('doctorId');
  const slotStatusText = document.getElementById('slotStatusText');

  if (!dateInput || !slotsContainer) return;

  // Set min date to today, max date to 30 days from now
  const today = new Date();
  const yyyy = today.getFullYear();
  const mm = String(today.getMonth() + 1).padStart(2, '0');
  const dd = String(today.getDate()).padStart(2, '0');
  dateInput.min = `${yyyy}-${mm}-${dd}`;

  const maxDate = new Date();
  maxDate.setDate(maxDate.getDate() + 30);
  const max_yyyy = maxDate.getFullYear();
  const max_mm = String(maxDate.getMonth() + 1).padStart(2, '0');
  const max_dd = String(maxDate.getDate()).padStart(2, '0');
  dateInput.max = `${max_yyyy}-${max_mm}-${max_dd}`;

  // Fetch slots whenever the date changes
  dateInput.addEventListener('change', () => {
    const selectedDate = dateInput.value;
    const doctorId = doctorIdInput.value;

    if (!selectedDate || !doctorId) return;

    // Reset selected slot
    timeInput.value = '';
    if (bookSubmitBtn) bookSubmitBtn.disabled = true;

    slotStatusText.innerHTML = '<span style="color: var(--teal-primary);">⏳ Fetching doctor schedule and available slots...</span>';
    slotsContainer.innerHTML = '';

    fetch(`/api/doctor-slots?doctor_id=${doctorId}&date=${selectedDate}`)
      .then(response => response.json())
      .then(data => {
        if (!data.success) {
          slotStatusText.innerHTML = `<span style="color: var(--danger);">${data.message || 'Error fetching slots.'}</span>`;
          return;
        }

        const slots = data.slots;
        if (!slots || slots.length === 0) {
          slotStatusText.innerHTML = `
            <div style="padding: 1rem; background: var(--warning-bg); border-radius: var(--radius-md); color: #92400e;">
              <strong>ℹ️ No slots scheduled on ${data.day_name}.</strong><br>
              <small>Doctor is typically available on: <strong>${data.available_days.join(', ') || 'Contact clinic'}</strong></small>
            </div>
          `;
          return;
        }

        const availableCount = slots.filter(s => !s.is_booked).length;
        slotStatusText.innerHTML = `<span style="color: var(--slate-600);">📅 <strong>${data.day_name}</strong>: ${availableCount} of ${slots.length} slots available</span>`;

        slots.forEach(slot => {
          const pill = document.createElement('div');
          pill.className = `slot-pill ${slot.is_booked ? 'booked' : ''}`;
          pill.textContent = slot.time;
          pill.title = slot.is_booked ? 'Already booked by another patient' : `Select ${slot.time}`;

          if (!slot.is_booked) {
            pill.addEventListener('click', () => {
              // Deselect all
              document.querySelectorAll('.slot-pill').forEach(p => p.classList.remove('selected'));
              pill.classList.add('selected');
              timeInput.value = slot.time;
              if (bookSubmitBtn) bookSubmitBtn.disabled = false;
            });
          }

          slotsContainer.appendChild(pill);
        });
      })
      .catch(err => {
        console.error('Error fetching doctor slots:', err);
        slotStatusText.innerHTML = '<span style="color: var(--danger);">Failed to load slots. Please check network and try again.</span>';
      });
  });

  // If date is already pre-filled, trigger change event
  if (dateInput.value) {
    dateInput.dispatchEvent(new Event('change'));
  }
});
