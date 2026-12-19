function basculerOngletAuth(mode) {
  const formConn = document.getElementById('form_connexion');
  const formInsc = document.getElementById('form_inscription');
  const tabConn = document.getElementById('tab_connexion');
  const tabInsc = document.getElementById('tab_inscription');

  if (mode === 'inscription') {
    formConn.classList.add('hidden');
    formInsc.classList.remove('hidden');
    tabInsc.className = 'py-2 px-3 rounded-md text-xs font-semibold flex items-center justify-center gap-1.5 transition-colors cursor-pointer bg-white text-[#001229] shadow-sm';
    tabConn.className = 'py-2 px-3 rounded-md text-xs font-semibold flex items-center justify-center gap-1.5 transition-colors cursor-pointer text-[#525866] hover:text-[#001229]';
  } else {
    formInsc.classList.add('hidden');
    formConn.classList.remove('hidden');
    tabConn.className = 'py-2 px-3 rounded-md text-xs font-semibold flex items-center justify-center gap-1.5 transition-colors cursor-pointer bg-white text-[#001229] shadow-sm';
    tabInsc.className = 'py-2 px-3 rounded-md text-xs font-semibold flex items-center justify-center gap-1.5 transition-colors cursor-pointer text-[#525866] hover:text-[#001229]';
  }
}

function togglePasswordVisibility(inputId, iconId) {
  const pwd = document.getElementById(inputId);
  const icon = document.getElementById(iconId);
  if (!pwd || !icon) return;
  if (pwd.type === 'password') {
    pwd.type = 'text';
    icon.innerText = 'visibility_off';
  } else {
    pwd.type = 'password';
    icon.innerText = 'visibility';
  }
}

function fermerToastDeconnexion() {
  const toast = document.getElementById('logout_toast');
  if (toast) {
    toast.style.opacity = '0';
    setTimeout(function() { toast.style.display = 'none'; }, 500);
  }
}

document.addEventListener('DOMContentLoaded', function() {
  const alertBox = document.getElementById('alert_box');
  if (alertBox) {
    setTimeout(function() {
      alertBox.style.opacity = '0';
      setTimeout(function() { alertBox.style.display = 'none'; }, 500);
    }, 6500);
  }

  const toast = document.getElementById('logout_toast');
  if (toast) {
    try {
      const url = new URL(window.location.href);
      if (url.searchParams.has('deconnexion')) {
        url.searchParams.delete('deconnexion');
        window.history.replaceState({}, document.title, url.toString());
      }
    } catch {}
    setTimeout(fermerToastDeconnexion, 4500);
  }
});
