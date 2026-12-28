/**
 * MediSync - Dashboard Operations Script
 * Handles Rescheduling, Cancellations, Status Updates, and Modals
 */

// Cancellation Confirmation
function confirmCancelAppointment(appointmentId, appointmentNumber) {
  const modal = document.getElementById('cancelModal');
  const idInput = document.getElementById('cancelAppointmentId');
  const numSpan = document.getElementById('cancelAppointmentNum');

  if (idInput) idInput.value = appointmentId;
  if (numSpan) numSpan.textContent = appointmentNumber;
  openModal('cancelModal');
}

// Reschedule Modal Populator & Slot Fetcher
function openRescheduleModal(appointmentId, appointmentNumber, doctorId, doctorName) {
  const modal = document.getElementById('rescheduleModal');
  const idInput = document.getElementById('rescheduleAppointmentId');
  const docIdInput = document.getElementById('rescheduleDoctorId');
  const numSpan = document.getElementById('rescheduleAppointmentNum');
  const docNameSpan = document.getElementById('rescheduleDoctorName');
  const dateInput = document.getElementById('rescheduleDate');
  const slotsDiv = document.getElementById('rescheduleSlots');
  const timeInput = document.getElementById('rescheduleTime');
  const submitBtn = document.getElementById('rescheduleSubmitBtn');

  if (idInput) idInput.value = appointmentId;
  if (docIdInput) docIdInput.value = doctorId;
  if (numSpan) numSpan.textContent = appointmentNumber;
  if (docNameSpan) docNameSpan.textContent = doctorName;
  if (timeInput) timeInput.value = '';
  if (submitBtn) submitBtn.disabled = true;

  // Set min/max date
  const today = new Date();
  const yyyy = today.getFullYear();
  const mm = String(today.getMonth() + 1).padStart(2, '0');
  const dd = String(today.getDate()).padStart(2, '0');
  dateInput.min = `${yyyy}-${mm}-${dd}`;
  dateInput.value = '';
  slotsDiv.innerHTML = '<p style="color: var(--slate-500); font-size: 0.85rem;">Please select a new appointment date above.</p>';

  dateInput.onchange = () => {
    const newDate = dateInput.value;
    if (!newDate) return;

    timeInput.value = '';
    if (submitBtn) submitBtn.disabled = true;
    slotsDiv.innerHTML = '<span style="color: var(--teal-primary);">⏳ Checking available slots...</span>';

    fetch(`/api/doctor-slots?doctor_id=${doctorId}&date=${newDate}`)
      .then(res => res.json())
      .then(data => {
        if (!data.success || !data.slots || data.slots.length === 0) {
          slotsDiv.innerHTML = `<span style="color: #92400e;">No slots available on this day. Available days: ${data.available_days ? data.available_days.join(', ') : 'None'}</span>`;
          return;
        }

        slotsDiv.innerHTML = '';
        data.slots.forEach(slot => {
          const pill = document.createElement('div');
          pill.className = `slot-pill ${slot.is_booked ? 'booked' : ''}`;
          pill.textContent = slot.time;

          if (!slot.is_booked) {
            pill.addEventListener('click', () => {
              slotsDiv.querySelectorAll('.slot-pill').forEach(p => p.classList.remove('selected'));
              pill.classList.add('selected');
              timeInput.value = slot.time;
              if (submitBtn) submitBtn.disabled = false;
            });
          }

          slotsDiv.appendChild(pill);
        });
      })
      .catch(err => {
        console.error(err);
        slotsDiv.innerHTML = '<span style="color: var(--danger);">Failed to load slots.</span>';
      });
  };

  openModal('rescheduleModal');
}

// Doctor Reject Appointment Modal
function openRejectModal(appointmentId, patientName) {
  const idInput = document.getElementById('rejectAppointmentId');
  const patientSpan = document.getElementById('rejectPatientName');
  if (idInput) idInput.value = appointmentId;
  if (patientSpan) patientSpan.textContent = patientName;
  openModal('rejectModal');
}

// Doctor Complete Appointment & Add Prescription Modal
function openCompleteModal(appointmentId, patientName, existingNotes) {
  const idInput = document.getElementById('completeAppointmentId');
  const patientSpan = document.getElementById('completePatientName');
  const notesText = document.getElementById('prescriptionNotes');

  if (idInput) idInput.value = appointmentId;
  if (patientSpan) patientSpan.textContent = patientName;
  if (notesText) notesText.value = existingNotes || '';
  openModal('completeModal');
}

// View Appointment Slip / Print Receipt
function printAppointmentSlip(elementId) {
  const printContent = document.getElementById(elementId).innerHTML;
  const originalContent = document.body.innerHTML;
  document.body.innerHTML = printContent;
  window.print();
  document.body.innerHTML = originalContent;
  window.location.reload();
}
