(function () {
  'use strict';

  // Version 2: Google Analytics joined the optional cookies on 4 December 2026,
  // so earlier choices (made for Meta Pixel alone) are not reused.
  var STORAGE_KEY = 'ott_optional_cookie_consent_v2';
  var banner;

  function getConsent() {
    try { return window.localStorage.getItem(STORAGE_KEY); } catch (error) { return null; }
  }

  function saveConsent(value) {
    try { window.localStorage.setItem(STORAGE_KEY, value); } catch (error) { /* The banner will be shown again if storage is unavailable. */ }
  }

  // Promote every <script type="text/plain" data-cookie-category="marketing">
  // on the page to a real script. Nothing in these blocks runs until the
  // visitor accepts marketing cookies.
  function loadMarketingScripts() {
    if (window.__ottMarketingScriptsLoaded) return;
    window.__ottMarketingScriptsLoaded = true;

    var gated = document.querySelectorAll('script[type="text/plain"][data-cookie-category="marketing"]');
    for (var i = 0; i < gated.length; i++) {
      var source = gated[i];
      if (source.getAttribute('data-cookie-activated')) continue;
      source.setAttribute('data-cookie-activated', '1');
      if (source.id === 'ott-meta-pixel-code') window.__ottMetaPixelLoaded = true;

      var script = document.createElement('script');
      for (var j = 0; j < source.attributes.length; j++) {
        var attr = source.attributes[j];
        if (attr.name === 'type' || attr.name === 'id' || attr.name.indexOf('data-cookie-') === 0) continue;
        script.setAttribute(attr.name, attr.value);
      }
      if (source.src) script.src = source.src;
      else script.text = source.textContent;
      document.head.appendChild(script);
    }
  }

  function gated(vendor) {
    return document.querySelector('script[type="text/plain"][data-cookie-category="marketing"][data-cookie-vendor="' + vendor + '"]');
  }

  function bannerPurpose() {
    var names = [];
    var ads = false;
    if (gated('google-analytics')) names.push('Google Analytics');
    if (document.getElementById('ott-meta-pixel-code')) { names.push('Meta Pixel'); ads = true; }
    if (gated('travelpayouts')) { names.push('TravelPayouts'); ads = true; }
    if (!names.length) { names.push('Meta Pixel'); ads = true; }
    var list = names.length > 1 ? names.slice(0, -1).join(', ') + ' and ' + names[names.length - 1] : names[0];
    var purpose = ads ? (gated('google-analytics') ? 'visits and our ads' : 'our ads') : 'visits to this site';
    return { text: 'Allow ' + list + ' to measure ' + purpose + '?', plural: names.length > 1 };
  }

  function hideBanner() {
    if (banner) banner.hidden = true;
  }

  // When a visitor says no after an earlier yes, remove the Google Analytics
  // cookies already on their device. Nothing further is sent once the page
  // is left, because the gated scripts only run after an accepted choice.
  function clearAnalyticsCookies() {
    var host = window.location.hostname;
    var domains = ['', host, '.' + host, '.' + host.split('.').slice(-2).join('.')];
    var cookies = document.cookie ? document.cookie.split('; ') : [];
    for (var i = 0; i < cookies.length; i++) {
      var name = cookies[i].split('=')[0];
      if (name.indexOf('_ga') !== 0) continue;
      for (var j = 0; j < domains.length; j++) {
        document.cookie = name + '=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/' + (domains[j] ? '; domain=' + domains[j] : '');
      }
    }
  }

  function setConsent(value) {
    saveConsent(value);
    hideBanner();
    if (value === 'accepted') loadMarketingScripts();
    else clearAnalyticsCookies();
  }

  function showBanner() {
    if (!banner) return;
    banner.hidden = false;
    var reject = banner.querySelector('[data-cookie-reject]');
    if (reject) reject.focus();
  }

  function createBanner() {
    var style = document.createElement('style');
    style.textContent = '.ott-cookie-banner{position:fixed;z-index:1000;left:50%;bottom:.75rem;transform:translateX(-50%);display:flex;align-items:center;justify-content:space-between;gap:1rem;width:min(calc(100% - 1.5rem),72rem);padding:.75rem .85rem;background:#101432;color:#FFF4DF;border:1px solid rgba(169,181,255,.45);border-radius:.8rem;box-shadow:0 .75rem 2.5rem rgba(0,0,0,.4);font:400 13px/1.4 Inter,system-ui,sans-serif}.ott-cookie-banner[hidden]{display:none}.ott-cookie-banner p{margin:0}.ott-cookie-banner strong{display:block;margin-bottom:.1rem;font-size:.86rem}.ott-cookie-banner a{color:#DCC8FF}.ott-cookie-actions{display:flex;flex:0 0 auto;gap:.5rem}.ott-cookie-button{min-height:2.4rem;padding:.5rem .75rem;border-radius:.55rem;border:1px solid #A9B5FF;background:transparent;color:#FFF4DF;font:600 .82rem Inter,system-ui,sans-serif;white-space:nowrap;cursor:pointer}.ott-cookie-button--accept{border-color:#FF6B72;background:#FF6B72;color:#090B24}.ott-cookie-button:focus-visible{outline:3px solid #DCC8FF;outline-offset:3px}@media(max-width:42rem){.ott-cookie-banner{align-items:stretch;flex-direction:column;gap:.65rem}.ott-cookie-actions{display:grid;grid-template-columns:1fr 1fr}.ott-cookie-button{width:100%}}';
    document.head.appendChild(style);

    var purpose = bannerPurpose();
    banner = document.createElement('aside');
    banner.className = 'ott-cookie-banner';
    banner.setAttribute('aria-label', 'Cookie choices');
    banner.setAttribute('role', 'region');
    banner.innerHTML = '<div class="ott-cookie-copy"><strong>Optional cookies</strong><p>' + purpose.text + ' The site works without ' + (purpose.plural ? 'them' : 'it') + '. <a href="/cookies/">Cookie policy</a></p></div><div class="ott-cookie-actions"><button class="ott-cookie-button" type="button" data-cookie-reject>No thanks</button><button class="ott-cookie-button ott-cookie-button--accept" type="button" data-cookie-accept>Allow</button></div>';
    document.body.appendChild(banner);

    banner.querySelector('[data-cookie-reject]').addEventListener('click', function () { setConsent('rejected'); });
    banner.querySelector('[data-cookie-accept]').addEventListener('click', function () { setConsent('accepted'); });
  }

  function initialise() {
    createBanner();
    var consent = getConsent();
    if (consent === 'accepted') {
      hideBanner();
      loadMarketingScripts();
    }
    else if (consent === 'rejected') hideBanner();

    document.addEventListener('click', function (event) {
      var target = event.target.closest('[data-cookie-settings]');
      if (!target) return;
      event.preventDefault();
      showBanner();
    });
  }

  window.outThereCookieSettings = showBanner;
  document.addEventListener('DOMContentLoaded', initialise);
}());
