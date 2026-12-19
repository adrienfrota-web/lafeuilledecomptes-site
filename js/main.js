/* LaFeuilleDeComptes — scripts du site vitrine (aucun cookie, aucun traceur). */

/* ---- Configuration à compléter avant la mise en ligne ----------------------
   endpoints : URL d'envoi de chaque formulaire (Formspree, Brevo, Basin, etc.).
               Tant qu'une URL est vide, le formulaire affiche qu'il n'est pas branché
               et n'envoie RIEN (aucune fausse confirmation).
   testeurs  : places du programme testeurs, à mettre à jour à la main. */
/* L'e-mail de contact est injecté à la génération du site (attribut data-contact de <html>). */
const CONTACT = document.documentElement.dataset.contact || '';
const mailLink = () => CONTACT ? '<a href="mailto:' + CONTACT + '">' + CONTACT + '</a>' : 'la page Contact';
const CONFIG = {
  endpoints: { waitlist: '', testeurs: '', contact: '', exemple: '' },
  freeFileUrl: '',
  testeurs: { total: 15, taken: 0 }
};

/* Menu mobile */
const burger = document.getElementById('menu');
const nav = document.getElementById('nav');
if (burger && nav) {
  burger.addEventListener('click', () => {
    const open = nav.classList.toggle('open');
    burger.setAttribute('aria-expanded', open);
  });
}

/* Filtre de la boutique */
const chips = document.querySelectorAll('.chip[data-c]');
chips.forEach(ch => ch.addEventListener('click', () => {
  chips.forEach(c => c.setAttribute('aria-pressed', c === ch));
  const c = ch.dataset.c;
  document.querySelectorAll('.card[data-cat]').forEach(card => {
    card.hidden = !(c === 'Tout' || card.dataset.cat === c);
  });
}));

/* Galerie de la page produit */
const main = document.getElementById('gal-main');
document.querySelectorAll('.thumbs button').forEach(b => b.addEventListener('click', () => {
  main.src = b.dataset.src; main.alt = b.dataset.alt;
  document.querySelectorAll('.thumbs button').forEach(x => x.removeAttribute('aria-current'));
  b.setAttribute('aria-current', 'true');
}));

/* Compteur de places testeurs */
document.querySelectorAll('[data-places]').forEach(el => {
  const left = Math.max(CONFIG.testeurs.total - CONFIG.testeurs.taken, 0);
  el.textContent = left + ' place' + (left > 1 ? 's' : '') + ' restante' + (left > 1 ? 's' : '') + ' sur ' + CONFIG.testeurs.total;
});

/* Pré-sélection d'un modèle dans la liste d'attente */
document.querySelectorAll('a[data-wait]').forEach(a => a.addEventListener('click', () => {
  const sel = document.querySelector('#attente select[name=modele]');
  if (sel) sel.value = a.dataset.wait;
}));

/* Formulaires : n'affiche un succès que si l'envoi a réellement abouti */
document.querySelectorAll('form[data-form]').forEach(form => {
  const msg = form.querySelector('.form-msg');
  const show = (t, html) => { msg.innerHTML = html || t; msg.classList.add('on'); };
  form.addEventListener('submit', async e => {
    e.preventDefault();
    if (form.querySelector('.hp input').value) return;           // anti-spam
    const url = CONFIG.endpoints[form.dataset.form];
    if (!url) {
      show('', 'Ce formulaire n\u2019est pas encore branché : rien n\u2019a été envoyé. En attendant, écris-moi : ' + mailLink() + '.');
      return;
    }
    try {
      const r = await fetch(url, { method: 'POST', body: new FormData(form), headers: { Accept: 'application/json' } });
      if (!r.ok) throw new Error(r.status);
      form.reset();
      let extra = '';
      if (form.dataset.form === 'exemple' && CONFIG.freeFileUrl)
        extra = ' <a href="' + CONFIG.freeFileUrl + '">Télécharger le fichier</a>.';
      show('', 'Merci, c\u2019est bien reçu.' + extra);
    } catch (err) {
      show('', 'L\u2019envoi a échoué. Réessaie, ou écris-moi : ' + mailLink() + '.');
    }
  });
});

/* Tuiles de catégorie : active le filtre correspondant */
document.querySelectorAll('[data-cat-link]').forEach(a => a.addEventListener('click', () => {
  const chip = document.querySelector('.chip[data-c="' + a.dataset.catLink + '"]');
  if (chip) chip.click();
}));
