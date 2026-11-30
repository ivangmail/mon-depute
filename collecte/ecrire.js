/* Rédaction d'un message au député, envoyé par la messagerie du visiteur.

   Le message ne passe pas par le site : la page prépare seulement des liens vers
   la messagerie choisie, ou copie le message dans le presse-papiers. Un clic sur
   un bouton d'envoi est compté (député, scrutin éventuel, origine), sans cookie
   ni identifiant (décision de l'éditeur du 30/11/2026). */
(function () {
  'use strict';
  var bloc = document.getElementById('courrier');
  if (!bloc) return;
  var adresse = bloc.dataset.adresse;
  var objet = document.getElementById('courrier-objet');
  var texte = document.getElementById('courrier-texte');
  var retour = document.getElementById('courrier-retour');
  var e = encodeURIComponent;
  // Contexte du comptage : vote concerné (0 : aucun) et origine du visiteur.
  var contexte = { scrutin: '0', origine: 'site' };

  function compter() {
    if (!bloc.dataset.api || !bloc.dataset.depute || !navigator.sendBeacon) return;
    var corps = 'depute=' + e(bloc.dataset.depute) + '&scrutin=' + e(contexte.scrutin) +
      '&origine=' + e(contexte.origine);
    try {
      navigator.sendBeacon(bloc.dataset.api + '/api/clic',
        new Blob([corps], { type: 'application/x-www-form-urlencoded' }));
    } catch (erreur) { /* le comptage ne doit jamais gêner l'envoi */ }
  }
  ['envoi-gmail', 'envoi-outlook', 'envoi-yahoo', 'envoi-defaut', 'copier', 'envoi-x'].forEach(function (id) {
    var bouton = document.getElementById(id);
    if (bouton) bouton.addEventListener('click', compter);
  });

  function lien(id, url) {
    var a = document.getElementById(id);
    if (a) a.href = url;
  }

  // Les adresses des messageries web doivent rester identiques à celles de liens_envoi() (fiche.py).
  function actualiser() {
    var o = objet.value, t = texte.value;
    lien('envoi-gmail', 'https://mail.google.com/mail/?view=cm&fs=1&tf=cm&to=' + e(adresse) +
      '&su=' + e(o) + '&body=' + e(t));
    lien('envoi-outlook', 'https://outlook.live.com/mail/0/deeplink/compose?to=' + e(adresse) +
      '&subject=' + e(o) + '&body=' + e(t));
    lien('envoi-yahoo', 'https://compose.mail.yahoo.com/?to=' + e(adresse) +
      '&subject=' + e(o) + '&body=' + e(t));
    lien('envoi-defaut', 'mailto:' + adresse + '?subject=' + e(o) + '&body=' + e(t));
    // X : message public et court (mêmes règles que texte_x dans fiche.py).
    var x = document.getElementById('envoi-x');
    if (x) {
      var court = '@' + x.dataset.compte + ' ';
      if (contexte.scrutin !== '0') {
        court += o + ' : pourriez-vous expliquer ce vote ? ' +
          x.dataset.urlScrutin.replace('{}', contexte.scrutin);
      }
      x.href = 'https://twitter.com/intent/tweet?text=' + e(court);
    }
  }
  objet.addEventListener('input', actualiser);
  texte.addEventListener('input', actualiser);

  // « L'interroger sur ce vote » : le message est préparé dans le bloc, à compléter.
  [].forEach.call(document.querySelectorAll('a.interroger'), function (a) {
    a.addEventListener('click', function (evenement) {
      evenement.preventDefault();
      objet.value = a.dataset.objet;
      texte.value = a.dataset.texte;
      contexte.scrutin = /^\d{1,6}$/.test(a.dataset.scrutin || '') ? a.dataset.scrutin : '0';
      actualiser();
      retour.textContent = 'Le message a été préparé à partir de ce vote. Complétez-le, puis choisissez comment l’envoyer.';
      bloc.scrollIntoView({ block: 'start' });
      texte.focus();
    });
  });

  document.getElementById('copier').addEventListener('click', function () {
    var complet = 'À : ' + adresse + '\nObjet : ' + objet.value + '\n\n' + texte.value;
    function echec() {
      texte.focus();
      texte.select();
      retour.textContent = 'La copie automatique n’a pas fonctionné : le message est sélectionné, copiez-le avec Ctrl+C, puis écrivez à ' + adresse + '.';
    }
    if (!navigator.clipboard) { echec(); return; }
    navigator.clipboard.writeText(complet).then(function () {
      retour.textContent = 'Message copié, avec l’adresse et l’objet : collez-le dans votre messagerie.';
    }, echec);
  });

  // Lien « L'interroger sur ce vote » d'une lettre : le message préparé arrive dans
  // l'adresse de la page (?objet=…&texte=…#courrier). Il n'est placé que dans les
  // champs, jamais interprété comme du HTML, et le visiteur le relit avant d'envoyer.
  var recu = new URLSearchParams(window.location.search);
  if (recu.get('origine') === 'lettre') contexte.origine = 'lettre';
  if (/^\d{1,6}$/.test(recu.get('scrutin') || '')) contexte.scrutin = recu.get('scrutin');
  if (recu.get('objet') && recu.get('texte')) {
    objet.value = recu.get('objet').slice(0, 300);
    texte.value = recu.get('texte').slice(0, 4000);
    retour.textContent = 'Le message a été préparé à partir de votre lettre. Complétez-le, puis choisissez comment l’envoyer.';
  }

  actualiser();
})();
