/**
 * MediSync - Doctor Search and Filter Script
 */

document.addEventListener('DOMContentLoaded', () => {
  const searchInput = document.getElementById('searchQuery');
  const specSelect = document.getElementById('specializationFilter');
  const sortSelect = document.getElementById('sortBy');
  const cardsContainer = document.getElementById('doctorCardsContainer');
  const resultCount = document.getElementById('resultCount');
  const noResultsDiv = document.getElementById('noResults');

  if (!cardsContainer) return;

  const cards = Array.from(cardsContainer.getElementsByClassName('doctor-card'));

  function filterDoctors() {
    const query = (searchInput ? searchInput.value : '').toLowerCase().trim();
    const selectedSpec = (specSelect ? specSelect.value : '').toLowerCase().trim();
    const sortBy = sortSelect ? sortSelect.value : 'recommended';

    let visibleCount = 0;

    cards.forEach(card => {
      const name = (card.dataset.name || '').toLowerCase();
      const spec = (card.dataset.specialization || '').toLowerCase();
      const hospital = (card.dataset.hospital || '').toLowerCase();
      const qualification = (card.dataset.qualification || '').toLowerCase();

      const matchesQuery = !query || name.includes(query) || hospital.includes(query) || qualification.includes(query);
      const matchesSpec = !selectedSpec || spec === selectedSpec || spec.includes(selectedSpec);

      if (matchesQuery && matchesSpec) {
        card.style.display = 'flex';
        visibleCount++;
      } else {
        card.style.display = 'none';
      }
    });

    // Sorting
    const visibleCards = cards.filter(c => c.style.display !== 'none');
    visibleCards.sort((a, b) => {
      if (sortBy === 'fee_asc') {
        return parseFloat(a.dataset.fee) - parseFloat(b.dataset.fee);
      } else if (sortBy === 'fee_desc') {
        return parseFloat(b.dataset.fee) - parseFloat(a.dataset.fee);
      } else if (sortBy === 'exp_desc') {
        return parseInt(b.dataset.exp) - parseInt(a.dataset.exp);
      }
      return 0;
    });

    visibleCards.forEach(c => cardsContainer.appendChild(c));

    if (resultCount) {
      resultCount.textContent = `${visibleCount} Doctor${visibleCount === 1 ? '' : 's'} available`;
    }

    if (noResultsDiv) {
      noResultsDiv.style.display = visibleCount === 0 ? 'block' : 'none';
    }
  }

  if (searchInput) searchInput.addEventListener('input', filterDoctors);
  if (specSelect) specSelect.addEventListener('change', filterDoctors);
  if (sortSelect) sortSelect.addEventListener('change', filterDoctors);

  filterDoctors();
});
