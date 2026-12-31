// Language switch for the plain pages (help, install, about, privacy, terms, check), with the same saved choice as
// the home page (owner, 2026-12-30). The page's language is set in <head> before it draws; this file adds the
// button, the page title in each language, and section links: the Arabic copy of a page has the same section ids
// with "ar-" in front, so privacy.html#account opens the right section in either language.
(function () {
  var h = document.documentElement;
  // the theme saved on the home page; with none, page.css follows the phone (owner, 2026-12-31)
  try { var th = localStorage.getItem('hk_theme'); if (th === 'light' || th === 'dark') h.classList.add(th); } catch (e) { }
  function goHash() {
    var id = decodeURIComponent(location.hash.slice(1)).replace(/^ar-/, ''); if (!id) return;
    var el = document.getElementById(h.lang === 'ar' ? 'ar-' + id : id) || document.getElementById(id);
    if (el) el.scrollIntoView();
  }
  function apply(l) {
    h.lang = l; h.dir = l === 'ar' ? 'rtl' : 'ltr';
    var t = h.getAttribute('data-title-' + l); if (t) document.title = t;
    document.dispatchEvent(new CustomEvent('hk-lang', { detail: l }));
  }
  apply(h.lang === 'ar' ? 'ar' : 'en');
  var b = document.getElementById('lang');
  if (b) b.addEventListener('click', function () {
    var l = h.lang === 'ar' ? 'en' : 'ar'; apply(l);
    try { localStorage.setItem('hk_lang', l); } catch (e) { }
    goHash();
  });
  window.addEventListener('hashchange', goHash);
  if (location.hash) setTimeout(goHash, 0);
})();
