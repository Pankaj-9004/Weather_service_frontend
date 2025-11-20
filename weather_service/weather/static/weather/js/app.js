(function() {
  const body = document.body;
  const savedTheme = localStorage.getItem('theme');
  if (savedTheme === 'dark') body.classList.add('theme-dark');

  function toggleTheme() {
    body.classList.toggle('theme-dark');
    localStorage.setItem('theme', body.classList.contains('theme-dark') ? 'dark' : 'light');
  }

  // Expose to global for the topbar button
  window.__ws = { toggleTheme };
})();


document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.getElementById("themeToggle");
  toggle.addEventListener("click", () => {
    document.body.classList.toggle("theme-dark");  // Django theme toggle
    toggle.classList.toggle("day");               // Sun/Moon animation toggle
  });
});

// Profile dropdown toggle
function toggleProfileDropdown() {
    const dropdown = document.getElementById('profileDropdown');
    dropdown.classList.toggle('show');
}

// Close dropdown when clicking outside
document.addEventListener('click', function(event) {
    const profile = document.querySelector('.topbar__profile');
    const dropdown = document.getElementById('profileDropdown');
    
    if (!profile.contains(event.target)) {
        dropdown.classList.remove('show');
    }
});

// Sign out function
function signOut() {
    fetch('/authentication/signout/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value
        }
    })
    .then(response => {
        if (response.ok) {
            window.location.href = '/';
        }
    })
    .catch(error => {
        console.error('Sign out error:', error);
    });
}