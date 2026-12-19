const CFG = window.GARE_CONFIG || {};
const CHRONOS_DEF = CFG.chronosParCategorie || {};
const ANNEE_COURANTE = String(CFG.anneeEnCours || 2026);
const PREFIXES = {
  '01': 'FCE/DIR/DEC',
  '02': 'FCE/DIR/NS',
  '03': 'FCE/DIR/INT',
  '04': 'FCE/DIR/EXT',
  '05': 'FCE/DIR/PV'
};

let confirmCallback = null;
let modifInitial = { pk: '', cat: '01', chrono: '', annee: ANNEE_COURANTE };

function ouvrirModal(id) {
  const el = document.getElementById(id);
  if (el) el.classList.remove('hidden');
}

function fermerModal(id) {
  const el = document.getElementById(id);
  if (el) el.classList.add('hidden');
}

function afficherMessage(texte, type = 'succes') {
  const zone = document.getElementById('toast-container');
  if (!zone) return;

  const box = document.createElement('div');
  box.className = 'pointer-events-auto flex items-center justify-between gap-3 px-4 py-3 rounded-lg shadow-lg text-white text-xs ' +
    (type === 'erreur' ? 'bg-red-600' : 'bg-emerald-700');
  box.innerHTML = '<span></span><button type="button" onclick="this.parentElement.remove()" class="text-white/80 hover:text-white cursor-pointer">&times;</button>';
  box.querySelector('span').textContent = texte;
  zone.appendChild(box);
  setTimeout(() => box.remove(), 4500);
}

function confirmerAction(titre, message, detail, onOk, couleurBtn) {
  document.getElementById('confirm-titre').textContent = titre;
  document.getElementById('confirm-message').textContent = message;

  const detailEl = document.getElementById('confirm-detail');
  if (detail) {
    detailEl.textContent = detail;
    detailEl.classList.remove('hidden');
  } else {
    detailEl.classList.add('hidden');
  }

  const btn = document.getElementById('confirm-btn-ok');
  btn.className = 'px-4 py-1.5 text-white rounded text-xs font-semibold cursor-pointer ' +
    (couleurBtn || 'bg-[#0051d5] hover:bg-blue-700');

  confirmCallback = onOk;
  ouvrirModal('modal-confirm');
}

function fermerConfirm(ok) {
  fermerModal('modal-confirm');
  const fn = confirmCallback;
  confirmCallback = null;
  if (ok && typeof fn === 'function') fn();
}

function rechargerProprement() {
  const url = new URL(window.location.href);
  url.searchParams.delete('action');
  url.searchParams.delete('pk');
  window.location.assign(url.toString());
}

async function chargerProchainChrono(cat, dateVal, excludePk) {
  const annee = (dateVal || '').split('-')[0] || ANNEE_COURANTE;
  const fallback = (annee === ANNEE_COURANTE && CHRONOS_DEF[cat])
    ? CHRONOS_DEF[cat]
    : (PREFIXES[cat] || 'FCE/DIR/DOC') + '/' + annee + '/001';

  try {
    let url = '/api/prochain-chrono/?categorie=' + encodeURIComponent(cat) + '&date_doc=' + encodeURIComponent(dateVal || '');
    if (excludePk) url += '&exclude_pk=' + encodeURIComponent(excludePk);
    const resp = await fetch(url);
    if (resp.ok) {
      const data = await resp.json();
      if (data && data.chrono) return data.chrono;
    }
  } catch {}
  return fallback;
}

function ouvrirModalAjout(cat) {
  document.getElementById('ajout-categorie').value = cat || '01';
  document.getElementById('ajout-date').value = new Date().toISOString().split('T')[0];
  document.getElementById('ajout-titre').value = '';
  document.getElementById('ajout-emetteur').value = 'Direction Générale FCE';
  document.getElementById('ajout-destinataire').value = '';
  ['err-ajout-fichier', 'err-ajout-titre', 'err-ajout-date'].forEach(id => document.getElementById(id).classList.add('hidden'));
  reinitialiserFichierAjout();
  actualiserChronoAjout();
  ouvrirModal('modal-ajout');
}

async function actualiserChronoAjout() {
  const cat = document.getElementById('ajout-categorie').value;
  const dateVal = document.getElementById('ajout-date').value;
  document.getElementById('ajout-chrono').value = await chargerProchainChrono(cat, dateVal);
}

function afficherApercuFichier(input) {
  const file = input.files && input.files[0];
  if (!file) return;
  document.getElementById('err-ajout-fichier').classList.add('hidden');
  document.getElementById('ajout-fichier-nom').textContent = file.name;
  const ko = file.size / 1024;
  document.getElementById('ajout-fichier-taille').textContent = '(' + (ko > 1024 ? (ko / 1024).toFixed(2) + ' Mo' : ko.toFixed(1) + ' Ko') + ')';
  document.getElementById('ajout-fichier-info').classList.remove('hidden');

  const img = document.getElementById('ajout-image-preview');
  if (file.type && file.type.startsWith('image/')) {
    const reader = new FileReader();
    reader.onload = ev => { img.src = ev.target.result; img.classList.remove('hidden'); };
    reader.readAsDataURL(file);
  } else {
    img.classList.add('hidden');
    img.src = '';
  }
}

function reinitialiserFichierAjout() {
  document.getElementById('ajout-fichier').value = '';
  document.getElementById('ajout-fichier-info').classList.add('hidden');
  const img = document.getElementById('ajout-image-preview');
  img.classList.add('hidden');
  img.src = '';
}

function validerAjoutDoc(e) {
  e.preventDefault();
  const form = e.target;
  const fichier = document.getElementById('ajout-fichier');
  const titre = document.getElementById('ajout-titre');
  const date = document.getElementById('ajout-date');
  const chrono = document.getElementById('ajout-chrono').value;

  let ok = true;
  if (!fichier.files || !fichier.files.length) { document.getElementById('err-ajout-fichier').classList.remove('hidden'); ok = false; }
  if (!titre.value.trim()) { document.getElementById('err-ajout-titre').classList.remove('hidden'); ok = false; }
  if (!date.value) { document.getElementById('err-ajout-date').classList.remove('hidden'); ok = false; }
  if (!ok) return;

  confirmerAction('Confirmer l\'enregistrement', 'Voulez-vous enregistrer ce document ?', chrono + ' — ' + titre.value.trim(), async () => {
    const btn = document.getElementById('btn-ajout-ok');
    btn.disabled = true;
    try {
      const resp = await fetch(form.action, { method: 'POST', headers: { 'X-Requested-With': 'XMLHttpRequest' }, body: new FormData(form) });
      const data = await resp.json().catch(() => ({}));
      if (resp.ok) {
        fermerModal('modal-ajout');
        sessionStorage.setItem('fce_toast', data.message || 'Document ajouté avec succès.');
        rechargerProprement();
      } else {
        afficherMessage(data.message || 'Erreur lors de l\'enregistrement.', 'erreur');
      }
    } catch {
      afficherMessage('Erreur de connexion au serveur.', 'erreur');
    } finally {
      btn.disabled = false;
    }
  }, 'bg-emerald-700 hover:bg-emerald-800');
}

function ouvrirModalModif(pk, chrono, titre, cat, dateDoc, emetteur, destinataire) {
  const dateVal = dateDoc || new Date().toISOString().split('T')[0];
  modifInitial = { pk: String(pk), cat: cat || '01', chrono: chrono || '', annee: dateVal.split('-')[0] };

  document.getElementById('form-modif-doc').action = '/documents/' + pk + '/modifier/';
  document.getElementById('modif-chrono').value = chrono || '';
  document.getElementById('modif-categorie').value = cat || '01';
  document.getElementById('modif-titre').value = titre || '';
  document.getElementById('modif-date').value = dateVal;
  document.getElementById('modif-emetteur').value = emetteur || 'Direction Générale FCE';
  document.getElementById('modif-destinataire').value = destinataire || '';
  document.getElementById('modif-fichier').value = '';
  document.getElementById('err-modif-titre').classList.add('hidden');
  document.getElementById('err-modif-date').classList.add('hidden');
  ouvrirModal('modal-modif');
}

async function actualiserChronoModif() {
  const cat = document.getElementById('modif-categorie').value;
  const dateVal = document.getElementById('modif-date').value;
  const annee = (dateVal || '').split('-')[0];
  if (cat === modifInitial.cat && annee === modifInitial.annee) {
    document.getElementById('modif-chrono').value = modifInitial.chrono;
    return;
  }
  document.getElementById('modif-chrono').value = await chargerProchainChrono(cat, dateVal, modifInitial.pk);
}

function validerModifDoc(e) {
  e.preventDefault();
  const form = e.target;
  const titre = document.getElementById('modif-titre');
  const date = document.getElementById('modif-date');
  const chrono = document.getElementById('modif-chrono').value;

  let ok = true;
  if (!titre.value.trim()) { document.getElementById('err-modif-titre').classList.remove('hidden'); ok = false; }
  if (!date.value) { document.getElementById('err-modif-date').classList.remove('hidden'); ok = false; }
  if (!ok) return;

  confirmerAction('Confirmer la modification', 'Enregistrer les modifications de ce document ?', chrono + ' — ' + titre.value.trim(), async () => {
    const btn = document.getElementById('btn-modif-ok');
    btn.disabled = true;
    try {
      const resp = await fetch(form.action, { method: 'POST', headers: { 'X-Requested-With': 'XMLHttpRequest' }, body: new FormData(form) });
      const data = await resp.json().catch(() => ({}));
      if (resp.ok) {
        fermerModal('modal-modif');
        sessionStorage.setItem('fce_toast', data.message || 'Modifications enregistrées.');
        rechargerProprement();
      } else {
        afficherMessage(data.message || 'Erreur lors de la modification.', 'erreur');
      }
    } catch {
      afficherMessage('Erreur de connexion au serveur.', 'erreur');
    } finally {
      btn.disabled = false;
    }
  });
}

function ouvrirModalSuppr(pk, chrono, titre, categorie) {
  document.getElementById('suppr-titre').textContent = titre;
  document.getElementById('suppr-chrono').textContent = chrono;
  document.getElementById('suppr-categorie').textContent = categorie;

  const form = document.getElementById('form-suppr-doc');
  form.action = '/documents/' + pk + '/supprimer/';
  form.onsubmit = async function(e) {
    e.preventDefault();
    const btn = document.getElementById('btn-suppr-ok');
    btn.disabled = true;
    try {
      const resp = await fetch(form.action, { method: 'POST', headers: { 'X-Requested-With': 'XMLHttpRequest' }, body: new FormData(form) });
      const data = await resp.json().catch(() => ({}));
      fermerModal('modal-suppr');
      if (resp.ok) {
        sessionStorage.setItem('fce_toast', data.message || 'Document supprimé.');
        if (window.REDIRECTION_APRES_SUPPRESSION) window.location.href = window.REDIRECTION_APRES_SUPPRESSION;
        else rechargerProprement();
      } else {
        afficherMessage(data.message || 'Erreur lors de la suppression.', 'erreur');
      }
    } catch {
      fermerModal('modal-suppr');
      afficherMessage('Erreur de connexion au serveur.', 'erreur');
    } finally {
      btn.disabled = false;
    }
  };
  ouvrirModal('modal-suppr');
}

document.addEventListener('DOMContentLoaded', () => {

  const msg = sessionStorage.getItem('fce_toast');
  if (msg) {
    sessionStorage.removeItem('fce_toast');
    afficherMessage(msg);
  }

  const djangoToasts = document.getElementById('django-toasts');
  if (djangoToasts) setTimeout(() => djangoToasts.remove(), 4500);

  const dz = document.getElementById('ajout-dropzone');
  const fi = document.getElementById('ajout-fichier');
  if (dz && fi) {
    dz.addEventListener('dragover', e => { e.preventDefault(); dz.classList.add('border-[#0051d5]'); });
    dz.addEventListener('dragleave', () => dz.classList.remove('border-[#0051d5]'));
    dz.addEventListener('drop', e => {
      e.preventDefault();
      dz.classList.remove('border-[#0051d5]');
      if (e.dataTransfer.files && e.dataTransfer.files[0]) {
        try { fi.files = e.dataTransfer.files; } catch {}
        afficherApercuFichier(fi);
      }
    });
  }

  const params = new URLSearchParams(window.location.search);
  if (params.get('action') === 'nouveau') {
    ouvrirModalAjout(params.get('cat') || '01');
  } else if (params.get('action') === 'modifier' && params.get('pk')) {
    const row = document.getElementById('doc-row-' + params.get('pk'));
    if (row) {
      ouvrirModalModif(row.dataset.pk, row.dataset.numeroChrono, row.dataset.titre, row.dataset.categorie, row.dataset.date, row.dataset.emetteur, row.dataset.destinataire);
    }
  }
});
