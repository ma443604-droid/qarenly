/* Qarenly analytics loader — one file, loaded by every page (the app + the 50 SEO pages).
 *
 * Active: GA4 (measurement ID below) + vercount (free, no account) for the on-page counter.
 * vercount fills any element with id vercount_value_site_pv / vercount_value_site_uv /
 * vercount_value_page_pv — the app footer shows "زائر / زيارة" from those.
 * To stop GA4, set the ID to "" — vercount keeps counting either way.
 */
window.QARENLY_GA_ID = "G-ETENV54L92";

(function () {
  var id = window.QARENLY_GA_ID;
  if (id) {
    var g = document.createElement('script');
    g.async = true;
    g.src = 'https://www.googletagmanager.com/gtag/js?id=' + id;
    document.head.appendChild(g);
    window.dataLayer = window.dataLayer || [];
    function gtag() { dataLayer.push(arguments); }
    window.gtag = gtag;
    gtag('js', new Date());
    gtag('config', id);
  }
  var s = document.createElement('script');
  s.async = true;
  s.src = 'https://events.vercount.one/js';
  (document.body || document.head).appendChild(s);
})();
