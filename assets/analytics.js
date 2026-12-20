/* Qarenly analytics loader — one file, loaded by every page (the app + the 46 SEO pages).
 *
 * Active now: vercount (free, no account) — counts page views and unique visitors
 * for the whole site and fills any element with id vercount_value_site_pv /
 * vercount_value_site_uv / vercount_value_page_pv (the app footer uses those).
 *
 * To switch to GA4: put the measurement ID below. Nothing else changes.
 * To switch to GoatCounter: replace the loader body with their snippet
 *   <script data-goatcounter="https://SITE.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
 * and keep the file name — every page already calls this file.
 */
window.QARENLY_GA_ID = "";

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
    return;
  }
  var s = document.createElement('script');
  s.async = true;
  s.src = 'https://events.vercount.one/js';
  (document.body || document.head).appendChild(s);
})();
