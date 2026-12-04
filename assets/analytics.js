/* Google Analytics for outtheretogether.com.
   This file is referenced from a <script type="text/plain"
   data-cookie-category="marketing" data-cookie-vendor="google-analytics"> tag,
   so the browser never fetches or runs it until the visitor presses Allow in
   the cookie notice (see assets/cookie-consent.js). Advertising features are
   switched off: it measures visits and clicks on the app buttons only. */
(function () {
  'use strict';
  if (window.__ottAnalyticsLoaded) return;
  window.__ottAnalyticsLoaded = true;

  var MEASUREMENT_ID = 'G-YZC368QR5Y';

  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }
  window.gtag = gtag;

  gtag('consent', 'default', {
    analytics_storage: 'granted',
    ad_storage: 'denied',
    ad_user_data: 'denied',
    ad_personalization: 'denied'
  });
  gtag('js', new Date());
  gtag('config', MEASUREMENT_ID, {
    allow_google_signals: false,
    allow_ad_personalization_signals: false
  });

  var loader = document.createElement('script');
  loader.async = true;
  loader.src = 'https://www.googletagmanager.com/gtag/js?id=' + MEASUREMENT_ID;
  document.head.appendChild(loader);

  function storeFor(href) {
    if (href.indexOf('apps.apple.com') > -1) return 'app_store';
    if (href.indexOf('play.google.com') > -1) return 'google_play';
    if (href.indexOf('app.outtheretogether.com') > -1) return 'web_app';
    return null;
  }

  document.addEventListener('click', function (event) {
    var link = event.target.closest && event.target.closest('a[href]');
    if (!link) return;
    var store = storeFor(link.href);
    if (!store) return;
    gtag('event', 'store_click', {
      store: store,
      link_url: link.href,
      page_path: window.location.pathname,
      transport_type: 'beacon'
    });
  });
}());
