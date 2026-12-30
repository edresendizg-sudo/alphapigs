// Content pages: analytics for phone/email taps, and the Spanish quote form.
document.querySelectorAll('a[href^="tel:"], a[href^="mailto:"]').forEach((link) => {
  link.addEventListener('click', () => {
    const isPhone = link.getAttribute('href').startsWith('tel:');
    window.gtag?.('event', isPhone ? 'click_to_call' : 'click_to_email', { link_location: location.pathname });
  });
});

// Spam senders: submissions that mention these domains are dropped quietly (no email, no lead).
// The same block also lives in the Make scenario (filter after the webhook).
const BLOCKED_SPAM_DOMAINS = ['ultraleadgeneration.com'];
function isBlockedSubmission(formData) {
  for (const value of formData.values()) {
    const text = String(value).toLowerCase();
    if (BLOCKED_SPAM_DOMAINS.some((domain) => text.includes(domain))) return true;
  }
  return false;
}

const esForm = document.querySelector('#es-quote');
if (esForm) {
  const SEGMENT_TO_REQUEST = { 'End users': 'End user', Distributors: 'Distributor', 'Rental & leasing companies': 'Rental company' };
  const submit = document.querySelector('#es-submit');
  const error = document.querySelector('#es-error');
  const thanks = document.querySelector('#es-thanks');
  const label = submit.textContent;

  esForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    if (!esForm.checkValidity()) {
      esForm.reportValidity();
      return;
    }
    const data = new FormData(esForm);
    data.set('Request type', SEGMENT_TO_REQUEST[data.get('Customer segment')] || 'End user');
    // Flag the lead so the team answers in Spanish.
    data.set('Special requests', `[Spanish page — reply in Spanish] ${data.get('Special requests') || ''}`.trim());
    submit.disabled = true;
    submit.textContent = 'Enviando…';
    error.hidden = true;
    try {
      if (!isBlockedSubmission(data)) {
        const response = await fetch(esForm.action, { method: 'POST', body: data });
        if (!response.ok) throw new Error('Quote service rejected the request');
        window.gtag?.('event', 'generate_lead', {
          customer_segment: data.get('Customer segment'),
          material: data.get('material'),
          page_language: 'es'
        });
      }
      esForm.hidden = true;
      thanks.hidden = false;
      thanks.focus();
    } catch {
      error.hidden = false;
    } finally {
      submit.disabled = false;
      submit.textContent = label;
    }
  });
}
