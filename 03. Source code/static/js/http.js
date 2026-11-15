/* Shared HTML transport. Domain adapters retain their status/error policies. */
(() => {
  function renderHTML(html) {
    document.open();
    document.write(html);
    document.close();
  }
  async function replacePage(response) {
    const html = await response.text();
    history.replaceState(null, '', response.url || location.href);
    renderHTML(html);
  }
  function saveDraft(endpoint, token, body, keepalive = false) {
    return fetch(endpoint, {method:'POST', keepalive,
      headers:{'Content-Type':'application/json','X-CSRFToken':token}, body});
  }
  window.NTHttp = Object.freeze({renderHTML, replacePage, saveDraft});
})();
