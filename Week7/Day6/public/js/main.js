document.addEventListener('DOMContentLoaded', () => {
  const menuBtn = document.getElementById('mobileMenuBtn');
  const mobileMenu = document.getElementById('mobileMenu');
  if (menuBtn && mobileMenu) {
    menuBtn.addEventListener('click', () => {
      mobileMenu.classList.toggle('hidden');
    });
  }

  document.querySelectorAll('.delete-confirm-form').forEach((form) => {
    form.addEventListener('submit', (e) => {
      const label = form.dataset.itemName || 'this item';
      if (!window.confirm(`Are you sure you want to delete ${label}?`)) {
        e.preventDefault();
      }
    });
  });
});
